from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
import uuid
from datetime import datetime
from enum import Enum
from .base import BaseSQLModel

if TYPE_CHECKING:
    from .conversation import Conversation


class MessageRole(str, Enum):
    user = "user"
    assistant = "assistant"
    system = "system"


class Message(BaseSQLModel, table=True):
    __tablename__ = "messages"

    conversation_id: uuid.UUID = Field(foreign_key="conversations.id", nullable=False)
    role: MessageRole = Field(nullable=False)
    content: str = Field(nullable=False)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata_: Optional[str] = Field(default=None)  # Store as JSON string

    # Relationships
    conversation: "Conversation" = Relationship(back_populates="messages")