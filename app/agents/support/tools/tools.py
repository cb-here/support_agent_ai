from .order import get_order
from .product import search_products
from .refund import request_refund
from .handoff import request_human

TOOLS = [
    get_order,
    search_products,
    request_refund,
    request_human
]