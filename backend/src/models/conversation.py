from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING, List
import uuid
from datetime import datetime
from .base import BaseSQLModel
from sqlalchemy import JSON


if TYPE_CHECKING:
    from .user import User
    from .message import Message


class Conversation(BaseSQLModel, table=True):
    __tablename__ = "conversations"

    user_id: uuid.UUID = Field(foreign_key="users.id", nullable=False)
    title: Optional[str] = Field(default=None)
    metadata_: Optional[str] = Field(default=None)  # Store as JSON string

    # Relationships
    user: "User" = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(back_populates="conversation")