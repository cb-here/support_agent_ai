from datetime import datetime 
from pydantic import BaseModel, ConfigDict, Field
from app.db.enums import RefundStatus

class RefundResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_item_id: int
    quantity: int
    amount_paise: int
    status: RefundStatus
    reason: str
    reviewed_by: str | None
    reviewed_at: datetime | None
    review_note: str | None
    created_at: datetime 
    updated_at: datetime


class RefundDecisionRequest(BaseModel):
    approved: bool
    reviewer: str = Field(min_length=1, max_length=100)
    note: str | None = Field(None, min_length=1, max_length=500) # default None 