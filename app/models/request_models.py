from pydantic import BaseModel, Field

class PlanTripRequest(BaseModel):
    session_id: str = Field(..., min_length=3)
    query: str = Field(..., min_length=10)
