from datetime import datetime 
from pydantic import BaseModel, ConfigDict, Field
from app.db.enums import RefundStatus
from app.schemas.thread import AgentSummary

class RefundResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_item_id: int
    quantity: int
    amount_paise: int
    status: RefundStatus
    reason: str
    reviewed_by_agent_id: int | None
    reviewed_by_agent: AgentSummary | None
    reviewed_at: datetime | None
    review_note: str | None
    created_at: datetime 
    updated_at: datetime



class RefundDecisionRequest(BaseModel):
    approved: bool
    note: str | None = Field(None, min_length=1, max_length=500) # default None 