from pydantic import BaseModel, Field
from uuid import UUID

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    thread_id: UUID | None = None

class ChatResponse(BaseModel):
    reply: str
    thread_id: UUID 