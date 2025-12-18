from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from sqlmodel import SQLModel, Field as SQLField
from datetime import datetime

# --- Pydantic Models (Unchanged) ---
class UserPreferences(BaseModel):
    mood: Optional[str] = Field(None, description="Current emotional state of the user")
    available_time: Optional[int] = Field(None, description="Time available in minutes")
    focus_area: Optional[str] = Field(None, description="User's desired focus")

class ActionItem(BaseModel):
    title: str
    description: str
    duration_min: int
    why_suggested: str

class ActionPlan(BaseModel):
    items: List[ActionItem]
    theme: str

class ReflectionAnalysis(BaseModel):
    sentiment: str
    key_themes: List[str]
    detected_constraints: UserPreferences

# --- SQLModel Models (Updated with Table Args) ---

class ConversationSession(SQLModel, table=True):
    # This prevents the "already defined" error during Streamlit reloads
    __table_args__ = {"extend_existing": True} 
    
    id: Optional[int] = SQLField(default=None, primary_key=True)
    start_time: datetime = SQLField(default_factory=datetime.utcnow)
    user_id: str

class InteractionLog(SQLModel, table=True):
    # This prevents the "already defined" error during Streamlit reloads
    __table_args__ = {"extend_existing": True}
    
    id: Optional[int] = SQLField(default=None, primary_key=True)
    session_id: int = SQLField(foreign_key="conversationsession.id")
    timestamp: datetime = SQLField(default_factory=datetime.utcnow)
    step_name: str
    input_data: str
    output_data: str