from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict


class TodoResponse(BaseModel):
    id: str  # Changed from int to str to handle UUID
    title: str
    description: Optional[str]
    completed: bool
    user_id: str  # Changed from int to str to handle UUID
    created_at: datetime
    updated_at: datetime


class UserResponse(BaseModel):
    id: str  # Changed from int to str to handle UUID
    email: str
    created_at: datetime
    updated_at: datetime