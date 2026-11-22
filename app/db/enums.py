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