from pydantic import BaseModel
from typing import List, Dict, Any

class PlannerStatus(BaseModel):
    step: str
    completed: bool
    message: str

class PlanTripResponse(BaseModel):
    session_id: str
    query: str
    final_plan: Dict[str, Any]
    status: List[PlannerStatus]
    memory_snapshot: Dict[str, Any]
