import streamlit as st
import os
from langchain_core.messages import HumanMessage, AIMessage
from src.graph import build_graph
from src.database import init_db, create_session

# --- Configuration ---
st.set_page_config(page_title="Syd | Wellbeing Agent", page_icon="🌿")

# --- Initialize ---
if "session_id" not in st.session_state:
    init_db()
    st.session_state.session_id = create_session(user_id="user_guest")
    st.session_state.messages = []
    st.session_state.graph = build_graph()

# --- UI Layout ---
st.title("🌿 Syd")
st.caption("Your personalized wellbeing companion.")

# Display Chat History
for msg in st.session_state.messages:
    if isinstance(msg, HumanMessage):
        with st.chat_message("user"):
            st.markdown(msg.content)
    elif isinstance(msg, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(msg.content)

# Input Handling
user_input = st.chat_input("How are you feeling today?")

if user_input:
    # 1. Display User Message
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # 2. Update History
    st.session_state.messages.append(HumanMessage(content=user_input))
    
    # 3. Run Graph
    with st.spinner("Reflecting..."):
        initial_state = {
            "messages": st.session_state.messages,
            "session_id": st.session_state.session_id,
            "analysis": {},
            "retrieved_content": [],
            "action_plan": {},
            "final_reply": ""
        }
        
        result = st.session_state.graph.invoke(initial_state)
        bot_response = result["final_reply"]
        plan = result.get("action_plan", {})

    # 4. Display Bot Response
    with st.chat_message("assistant"):
        st.markdown(bot_response)
        
        # Display Structured Plan nicely
        if plan and plan.get("items"):
            st.divider()
            st.subheader(f"✨ Suggested Plan: {plan.get('theme', 'Wellbeing')}")
            for item in plan["items"]:
                with st.expander(f"**{item['title']}** ({item['duration_min']} mins)"):
                    st.write(item['description'])
                    st.info(f"💡 *Why?* {item['why_suggested']}")

    # 5. Append Bot Message to History
    st.session_state.messages.append(AIMessage(content=bot_response))