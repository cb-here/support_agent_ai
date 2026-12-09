from datetime import datetime 
from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from app.db.enums import ThreadStatus
from typing import Literal

class ThreadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    status: ThreadStatus
    handoff_requested_at: datetime | None
    assigned_agent: str | None

class ThreadUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)

class ClaimRequest(BaseModel):
    agent: str = Field(min_length=1, max_length=100)


class AgentReplyRequest(BaseModel):
    agent: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=5000)


class ReleaseRequest(BaseModel):
    agent: str = Field(min_length=1, max_length=100)
    message: str | None = Field(None, min_length=1, max_length=5000)

class ThreadMessage(BaseModel):
    role: Literal["customer", "bot", "human_agent"]
    content: str

class ThreadMessagesResponse(BaseModel):
    thread_id: UUID
    messages: list[ThreadMessage]