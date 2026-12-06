from pydantic import BaseModel, Field
from uuid import UUID
from app.db.enums import ThreadStatus

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    thread_id: UUID | None = None

class ChatResponse(BaseModel):
    reply: str | None
    status: ThreadStatus
    thread_id: UUID 