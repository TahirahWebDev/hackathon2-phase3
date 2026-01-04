from sqlmodel import Session, select
from typing import List, Optional, Dict, Any
from ..models.conversation import Conversation
from ..models.user import User
from ..models.todo import Todo
from ..models.message import Message
import uuid


class ConversationService:
    @staticmethod
    def create_conversation(session: Session, user_id: uuid.UUID, title: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Conversation:
        conversation = Conversation(
            user_id=user_id,
            title=title,
            metadata_=metadata
        )
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        return conversation

    @staticmethod
    def get_conversation_by_id(session: Session, conversation_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Conversation]:
        statement = select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user_id)
        result = session.exec(statement)
        return result.first()

    @staticmethod
    def get_conversations_by_user(session: Session, user_id: uuid.UUID) -> List[Conversation]:
        statement = select(Conversation).where(Conversation.user_id == user_id)
        results = session.exec(statement)
        return results.all()

    @staticmethod
    def update_conversation(session: Session, conversation_id: uuid.UUID, user_id: uuid.UUID,
                           title: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Optional[Conversation]:
        conversation = ConversationService.get_conversation_by_id(session, conversation_id, user_id)
        if not conversation:
            return None

        if title is not None:
            conversation.title = title
        if metadata is not None:
            conversation.metadata_ = metadata

        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        return conversation

    @staticmethod
    def delete_conversation(session: Session, conversation_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        conversation = ConversationService.get_conversation_by_id(session, conversation_id, user_id)
        if not conversation:
            return False

        session.delete(conversation)
        session.commit()
        return True

    @staticmethod
    def add_todo_to_conversation(session: Session, conversation_id: uuid.UUID, todo_id: uuid.UUID) -> bool:
        from ..models.conversation_todo import ConversationTodo

        # Check if the relationship already exists
        existing = session.get(ConversationTodo, (conversation_id, todo_id))
        if existing:
            return True  # Already exists

        # Create the association
        conversation_todo = ConversationTodo(
            conversation_id=conversation_id,
            todo_id=todo_id
        )
        session.add(conversation_todo)
        session.commit()
        return True

    @staticmethod
    def get_todos_for_conversation(session: Session, conversation_id: uuid.UUID) -> List[Todo]:
        from ..models.conversation_todo import ConversationTodo
        statement = select(Todo).join(ConversationTodo).where(ConversationTodo.conversation_id == conversation_id)
        results = session.exec(statement)
        return results.all()

    @staticmethod
    def get_conversation_context(session: Session, conversation_id: uuid.UUID, user_id: uuid.UUID, context_size: int = 5) -> Dict[str, Any]:
        """
        Retrieve conversation context including recent messages and associated todos.

        Args:
            session: Database session
            conversation_id: ID of the conversation
            user_id: ID of the user (for authorization)
            context_size: Number of recent messages to include in context

        Returns:
            Dictionary containing conversation context
        """
        # Verify user has access to this conversation
        conversation = ConversationService.get_conversation_by_id(session, conversation_id, user_id)
        if not conversation:
            return {"error": "Conversation not found or unauthorized"}

        # Get recent messages
        from ..services.message_service import MessageService
        recent_messages = MessageService.get_messages_by_conversation(session, conversation_id)
        # Get the most recent messages up to context_size
        recent_messages = recent_messages[-context_size:] if len(recent_messages) > context_size else recent_messages

        # Get associated todos
        todos = ConversationService.get_todos_for_conversation(session, conversation_id)

        # Format the context
        context = {
            "conversation_id": str(conversation_id),
            "title": conversation.title,
            "metadata": conversation.metadata_,
            "recent_messages": [
                {
                    "id": str(msg.id),
                    "role": msg.role.value,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat()
                }
                for msg in recent_messages
            ],
            "todos": [
                {
                    "id": str(todo.id),
                    "title": todo.title,
                    "description": todo.description,
                    "due_date": todo.due_date.isoformat() if todo.due_date else None,
                    "completed": todo.completed
                }
                for todo in todos
            ]
        }

        return context