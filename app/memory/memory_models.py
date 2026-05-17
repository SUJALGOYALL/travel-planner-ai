from pydantic import BaseModel
from datetime import datetime
from typing import Dict, Any

class ConversationRecord(BaseModel):
    session_id: str
    role: str
    message: str
    timestamp: datetime

class PreferenceRecord(BaseModel):
    session_id: str
    key: str
    value: str

class UserMemory(BaseModel):
    session_id: str
    conversation_history: list[Dict[str, Any]] = []
    user_preferences: dict[str, Any] = {}
    previous_trips: list[Dict[str, Any]] = []
    travel_style: str = ""
    favorite_destinations: list[str] = []
