from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .todo import Todo  # Only import for type checking


class User(SQLModel, table=True):
    __tablename__ = "user"  # Explicitly set table name to match DB

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, nullable=False, max_length=255)
    hashed_password: str = Field(nullable=False, max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationship to todos - using string reference to avoid circular import
    todos: List["Todo"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "select"})