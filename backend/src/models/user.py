from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
import uuid
from datetime import datetime
from .base import BaseSQLModel

if TYPE_CHECKING:
    from .conversation import Conversation
    from .todo import Todo


class User(BaseSQLModel, table=True):
    __tablename__ = "users"

    email: str = Field(unique=True, nullable=False)
    hashed_password: str = Field(nullable=False)
    name: str = Field(nullable=False)

    # Relationships
    todos: list["Todo"] = Relationship(back_populates="user")
    conversations: list["Conversation"] = Relationship(back_populates="user")