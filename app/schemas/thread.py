from datetime import datetime 
from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID

class ThreadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime

class ThreadUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    

