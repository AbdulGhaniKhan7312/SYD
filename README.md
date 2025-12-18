# Syd | Personalized Wellbeing AI Agent

Syd is a production-minded AI coaching backend designed to provide empathetic wellbeing support. It leverages a stateful **LangGraph** workflow to analyze user sentiment, retrieve curated wellbeing content, and generate actionable daily plans.

The system is designed to be **model-agnostic**, currently configured to run locally using **Ollama** for privacy and cost-efficiency.

## 🏗 Architecture & Design Reasoning

The workflow is orchestrated as a directed graph to ensure high-quality, structured output:

1.  **Analysis Node**: Uses the LLM to perform a "reflection" pass on user input. It extracts sentiment, key themes, and physical/time constraints.
2.  **Retrieval Node**: A heuristic search component that matches user themes against `wellbeing_content.json`.
3.  **Planner Node**: Maps the retrieved content to the user's specific context, generating a structured JSON action plan.
4.  **Responder Node**: Synthesizes the plan into a warm, empathetic conversational message.
5.  **Structured Logging**: Every step (input/output/timestamp) is logged to a local SQLite database using **SQLModel** for session checkpointing and auditability.



## 🛠 Tech Stack

* **Orchestration**: LangGraph / LangChain
* **LLM**: Ollama (Llama 3 / Mistral)
* **Interface**: Streamlit
* **Database/Logging**: SQLModel (SQLAlchemy + Pydantic)
* **Environment**: Python 3.10+

## 🚀 Getting Started

### 1. Prerequisites
* Install [Ollama](https://ollama.com/)
* Pull the Llama 3 model:
  ```bash
  ollama pull llama3
  ```

## Installation

```bash
git clone <your-repo-url>
cd syd-ai-wellbeing

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

```

## Running the Application

```bash
streamlit run app.py
```

## 📂 Project Structure

* app.py: Streamlit frontend and session management.
* src/graph.py: The core LangGraph logic and node definitions.
* src/models.py: Pydantic and SQLModel schemas (State & DB).
* src/utils.py: Content retrieval logic and data loaders.
* src/database.py: SQLite engine and logging utilities.
* data/wellbeing_content.json: Curated source of wellbeing interventions.

## 📝 Example Scenarios to Try

* Stress Relief: "I'm feeling really anxious about my presentation today."
* Physical Mobility: "I've been sitting at my desk for 4 hours and my neck hurts."
* Evening Reflection: "I've had a long day and want to clear my head before bed."

