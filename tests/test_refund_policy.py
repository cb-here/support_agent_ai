from datetime import datetime, timedelta, timezone

from app.db.enums import OrderStatus
from app.services.refund_policy import validate_refund_request

DELIVERED = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)


def check(**overrides):
    """A valid request by default; each test changes only what it's testing."""
    args = dict(
        status=OrderStatus.DELIVERED,
        delivered_at=DELIVERED,
        quantity_bought=1,
        quantity_already_requested=0,
        quantity_requested=1,
        now=DELIVERED + timedelta(days=1),
    )
    args.update(overrides)
    return validate_refund_request(**args)


def test_valid_request_is_allowed():
    assert check() is None


def test_one_second_after_window_is_expired():
    assert check(now=DELIVERED + timedelta(days=5, seconds=1)) == "refund_window_expired"


# --- the window boundary ---

def test_exactly_five_days_is_still_allowed():
    assert check(now=DELIVERED + timedelta(days=5)) is None


# --- order status ---

def test_shipped_order_cannot_be_refunded():
    assert check(status=OrderStatus.SHIPPED, delivered_at=None) == "order_not_delivered"


def test_cancelled_order_cannot_be_refunded():
    assert check(status=OrderStatus.CANCELLED) == "order_not_delivered"


def test_delivered_without_date_is_refused():
    assert check(delivered_at=None) == "delivered_date_missing"


# --- quantity ---

def test_zero_quantity_is_invalid():
    assert check(quantity_requested=0) == "invalid_quantity"


def test_negative_quantity_is_invalid():
    assert check(quantity_requested=-1) == "invalid_quantity"


def test_asking_for_more_than_bought_is_refused():
    assert check(quantity_requested=2) == "refund_quantity_exceeded"


# --- asking twice ---

def test_already_requested_item_is_refused():
    assert check(quantity_already_requested=1) == "already_requested"


def test_partial_refund_of_remaining_item_is_allowed():
    assert check(quantity_bought=2, quantity_already_requested=1) is None


def test_asking_for_more_than_remaining_is_refused():
    assert check(
        quantity_bought=3, quantity_already_requested=2, quantity_requested=2
    ) == "refund_quantity_exceeded"