from enum import StrEnum

class ProductCategory(StrEnum):
    PHONE = "phone"
    LAPTOP = "laptop"
    AUDIO = "audio"
    ACCESSORY = "accessory"
    WEARABLE = "wearable"

class ProductStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class OrderStatus(StrEnum):
    PLACED = "placed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    RETURNED = "returned"

class RefundStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class ThreadStatus(StrEnum):
    BOT = "bot"
    WAITING_FOR_HUMAN = "waiting_for_human"
    HUMAN = "human"