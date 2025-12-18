from sqlmodel import SQLModel, Session, create_engine, select
from src.models import ConversationSession, InteractionLog
import json

sqlite_file_name = "syd_logs.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
engine = create_engine(sqlite_url)

def init_db():
    # create_all is safe to call multiple times, 
    # but the models themselves needed the extend_existing fix above.
    SQLModel.metadata.create_all(engine)

def create_session(user_id: str) -> int:
    with Session(engine) as session:
        new_session = ConversationSession(user_id=user_id)
        session.add(new_session)
        session.commit()
        session.refresh(new_session)
        return new_session.id

def log_step(session_id: int, step_name: str, input_data: Any, output_data: Any):
    """Logs a specific step in the workflow."""
    try:
        # Serialize complex objects to string for simple logging
        inp_str = json.dumps(input_data, default=str) if not isinstance(input_data, str) else input_data
        out_str = json.dumps(output_data, default=str) if not isinstance(output_data, str) else output_data
        
        with Session(engine) as session:
            log_entry = InteractionLog(
                session_id=session_id,
                step_name=step_name,
                input_data=inp_str,
                output_data=out_str
            )
            session.add(log_entry)
            session.commit()
    except Exception as e:
        print(f"Logging failed: {e}")