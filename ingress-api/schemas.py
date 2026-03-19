# We define the structure of the events we expect. This ensures that any "trash" data is rejected before it even touches our message broker.
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class SentinelEvent(BaseModel):
    event_type: str = Field(..., example="auth_failure")
    source_service: str = Field(..., example="frontend-app")
    payload: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)