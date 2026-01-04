from sqlmodel import SQLModel
from typing import Optional
from pydantic import BaseModel
import uuid
from datetime import datetime
from sqlmodel import Field


class BaseSQLModel(SQLModel):
    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None