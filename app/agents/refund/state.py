from typing import TypedDict


class RefundDecision(TypedDict):
    approved: bool
    reviewer: str
    note: str | None

class RefundState(TypedDict):
    refund_id: int
    applied: bool | None
    decision: RefundDecision | None