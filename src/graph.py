import os
from typing import TypedDict, Annotated, List, Dict
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from src.models import ReflectionAnalysis, ActionPlan
from src.utils import load_content, retrieve_relevant_content
from src.database import log_step

# --- State Definition ---
class AgentState(TypedDict):
    messages: List[BaseMessage]
    session_id: int
    analysis: Dict
    retrieved_content: List[Dict]
    action_plan: Dict
    final_reply: str

# --- LLM Setup ---
# Ensure you have run `ollama pull llama3` (or your preferred model) in your terminal.
# We use format="json" for the structured nodes to ensure Pydantic compatibility.
llm = ChatOllama(model="llama3", temperature=0.7) 

# --- Node 1: Reflection & Analysis ---
def analyze_input(state: AgentState):
    """Reflects on user input to extract sentiment and constraints."""
    parser = PydanticOutputParser(pydantic_object=ReflectionAnalysis)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an empathetic wellbeing analyst. Analyze the conversation history. "
                   "Extract the user's current sentiment, key themes (e.g. stress, sleep, focus), "
                   "and any constraints (time available). \n"
                   "Return ONLY JSON matching this format: \n{format_instructions}"),
        ("user", "{conversation}")
    ])
    
    # Format conversation history
    history_str = "\n".join([f"{m.type}: {m.content}" for m in state['messages']])
    
    # NOTE: Local models are strict about JSON. 
    # We explicitly invoke with json format if supported, or rely on the prompt instructions.
    chain = prompt | llm | parser
    try:
        analysis = chain.invoke({
            "conversation": history_str,
            "format_instructions": parser.get_format_instructions()
        })
        log_step(state['session_id'], "analyze_input", history_str, analysis.dict())
        return {"analysis": analysis.dict()}
    except Exception as e:
        print(f"Analysis Parsing Error: {e}")
        # Fallback
        fallback = {"sentiment": "neutral", "key_themes": [], "detected_constraints": {}}
        return {"analysis": fallback}

# --- Node 2: Content Retrieval (Tooling) ---
def retrieve_knowledge(state: AgentState):
    """Retrieves structured content based on analysis."""
    all_content = load_content()
    relevant = retrieve_relevant_content(state['analysis'], all_content)
    
    log_step(state['session_id'], "retrieve_knowledge", state['analysis'], relevant)
    return {"retrieved_content": relevant}

# --- Node 3: Plan Generation ---
def create_plan(state: AgentState):
    """Generates specific action items."""
    parser = PydanticOutputParser(pydantic_object=ActionPlan)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Create a concise, actionable wellbeing plan based on the user's state and available content. "
                   "Select 1 or 2 items. Explain WHY you selected them. \n"
                   "Return ONLY JSON. \n\n"
                   "Available Content: {content}\n"
                   "User Analysis: {analysis}\n\n{format_instructions}"),
        ("user", "Generate the plan.")
    ])
    
    chain = prompt | llm | parser
    
    try:
        plan = chain.invoke({
            "content": state['retrieved_content'],
            "analysis": state['analysis'],
            "format_instructions": parser.get_format_instructions()
        })
        log_step(state['session_id'], "create_plan", state['retrieved_content'], plan.dict())
        return {"action_plan": plan.dict()}
    except Exception as e:
        print(f"Plan Parsing Error: {e}")
        return {"action_plan": {"items": [], "theme": "General Wellbeing"}}

# --- Node 4: Empathetic Response ---
def generate_response(state: AgentState):
    """Synthesizes the plan and empathy into a conversational reply."""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are Syd, a compassionate wellbeing companion. "
                   "Draft a warm, short response to the user. "
                   "Acknowledge their feelings ({sentiment}). "
                   "Then, gently present the suggested plan: {plan}. "
                   "Don't just list the plan, weave it into the conversation naturally."),
        ("user", "{last_user_message}")
    ])
    
    last_msg = state['messages'][-1].content
    
    chain = prompt | llm
    response = chain.invoke({
        "sentiment": state['analysis'].get('sentiment'),
        "plan": state['action_plan'],
        "last_user_message": last_msg
    })
    
    log_step(state['session_id'], "generate_response", state['action_plan'], response.content)
    return {"final_reply": response.content}

# --- Graph Construction ---
def build_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("analyze", analyze_input)
    workflow.add_node("retrieve", retrieve_knowledge)
    workflow.add_node("plan", create_plan)
    workflow.add_node("respond", generate_response)
    
    workflow.set_entry_point("analyze")
    
    workflow.add_edge("analyze", "retrieve")
    workflow.add_edge("retrieve", "plan")
    workflow.add_edge("plan", "respond")
    workflow.add_edge("respond", END)
    
    return workflow.compile()