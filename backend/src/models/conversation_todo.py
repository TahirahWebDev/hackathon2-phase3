from sqlmodel import SQLModel, Field
import uuid
from datetime import datetime
from .base import BaseSQLModel


class ConversationTodo(BaseSQLModel, table=True):
    __tablename__ = "conversation_todos"

    conversation_id: uuid.UUID = Field(foreign_key="conversations.id", primary_key=True)
    todo_id: uuid.UUID = Field(foreign_key="todos.id", primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)