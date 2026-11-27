from enum import StrEnum
from sqlalchemy import Enum

def str_enum(enum_cls: type[StrEnum]) -> Enum:
    return Enum(
        enum_cls, 
        native_enum=False,
        length=20, 
        values_callable=lambda e: [m.value for m in e],
        create_constraint=True
    )