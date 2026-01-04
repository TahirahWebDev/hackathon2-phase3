from sqlmodel import create_engine, Session
from typing import Generator
from .config import get_settings
from .models.user import User
from .models.todo import Todo
from .models.conversation import Conversation
from .models.message import Message
from .models.conversation_todo import ConversationTodo

# Get database URL from settings
settings = get_settings()
DATABASE_URL = settings.database_url

# Create the engine
engine = create_engine(DATABASE_URL, echo=True)


def create_db_and_tables():
    """Create database tables"""
    from .models.base import BaseSQLModel
    BaseSQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Get database session"""
    with Session(engine) as session:
        yield session