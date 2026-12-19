from datetime import datetime 
from pydantic import BaseModel, ConfigDict, Field, field_validator
from uuid import UUID
from app.db.enums import ThreadStatus
from typing import Literal

class AgentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str

class ThreadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    status: ThreadStatus
    handoff_requested_at: datetime | None
    assigned_agent_id: int | None
    assigned_agent: AgentSummary | None

class ThreadUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)

class AgentReplyRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    
    message: str = Field(min_length=1, max_length=5000)


class ReleaseRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str | None = Field(None, min_length=1, max_length=5000)

    @field_validator("message", mode="before")
    @classmethod
    def empty_message_to_none(cls, value):
        if isinstance(value, str) and not value.strip():
            return None

        return value

class ThreadMessage(BaseModel):
    role: Literal["customer", "bot", "human_agent"]
    content: str

class ThreadMessagesResponse(BaseModel):
    thread_id: UUID
    messages: list[ThreadMessage]