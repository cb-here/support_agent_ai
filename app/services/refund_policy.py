from datetime import datetime, timedelta
from app.db.enums import OrderStatus
from app.core.policy import RETURN_WINDOW_DAYS

def validate_refund_request(
        status: OrderStatus,
        delivered_at: datetime | None,
        quantity_bought: int,
        quantity_already_requested: int,
        quantity_requested: int,
        now: datetime
) -> str | None:
    if status != OrderStatus.DELIVERED:
        return "order_not_delivered"

    if delivered_at is None:
        return "delivered_date_missing"

    refund_deadline = delivered_at + timedelta(RETURN_WINDOW_DAYS)

    if now > refund_deadline:
        return "refund_window_expired"

    if quantity_requested <= 0:
        return "invalid_quantity"

    remaining_quantity = quantity_bought - quantity_already_requested

    if remaining_quantity == 0:
        return "already_requested"

    if quantity_requested > remaining_quantity:
        return "refund_quantity_exceeded"

    return None