from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
import uuid
from datetime import datetime
from .base import BaseSQLModel
from pydantic import field_serializer

if TYPE_CHECKING:
    from .user import User


class Todo(BaseSQLModel, table=True):
    __tablename__ = "todos"

    title: str = Field(nullable=False)
    description: Optional[str] = Field(default=None)
    due_date: Optional[datetime] = Field(default=None)
    completed: bool = Field(default=False)
    user_id: uuid.UUID = Field(foreign_key="users.id", nullable=False)

    # Relationships
    user: "User" = Relationship(back_populates="todos")

    @field_serializer("id")
    def serialize_id(self, id: uuid.UUID) -> str:
        return str(id)

    @field_serializer("user_id")
    def serialize_user_id(self, user_id: uuid.UUID) -> str:
        return str(user_id)