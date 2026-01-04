from sqlmodel import Session, select
from typing import List, Optional
from ..models.message import Message, MessageRole
from ..models.conversation import Conversation
import uuid


class MessageService:
    @staticmethod
    def create_message(session: Session, conversation_id: uuid.UUID, role: MessageRole, content: str, metadata: Optional[dict] = None) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            metadata_=metadata
        )
        session.add(message)
        session.commit()
        session.refresh(message)
        return message

    @staticmethod
    def get_messages_by_conversation(session: Session, conversation_id: uuid.UUID) -> List[Message]:
        statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.timestamp)
        results = session.exec(statement)
        return results.all()

    @staticmethod
    def get_message_by_id(session: Session, message_id: uuid.UUID) -> Optional[Message]:
        return session.get(Message, message_id)

    @staticmethod
    def update_message(session: Session, message_id: uuid.UUID, content: Optional[str] = None, 
                       metadata: Optional[dict] = None) -> Optional[Message]:
        message = MessageService.get_message_by_id(session, message_id)
        if not message:
            return None

        if content is not None:
            message.content = content
        if metadata is not None:
            message.metadata_ = metadata

        session.add(message)
        session.commit()
        session.refresh(message)
        return message

    @staticmethod
    def delete_message(session: Session, message_id: uuid.UUID) -> bool:
        message = MessageService.get_message_by_id(session, message_id)
        if not message:
            return False

        session.delete(message)
        session.commit()
        return True

    @staticmethod
    def get_latest_message_by_conversation(session: Session, conversation_id: uuid.UUID) -> Optional[Message]:
        statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.timestamp.desc()).limit(1)
        result = session.exec(statement)
        return result.first()