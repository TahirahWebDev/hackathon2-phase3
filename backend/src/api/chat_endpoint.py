from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlmodel import Session
from ..database import get_session, engine
from ..services.agent_service import AgentService
from ..services.conversation_service import ConversationService
from ..services.message_service import MessageService
from ..models.message import MessageRole
from .auth import get_current_user_id
import uuid
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    todo_id: Optional[str] = None


@router.post("/chat", response_model=ChatResponse)
async def chat(
    chat_request: ChatRequest,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    try:
        logger.info(f"Processing chat request for user: {user_id}")

        agent_service = AgentService(session)
        result = await agent_service.process_user_message(
            user_id=user_id,
            message=chat_request.message,
            conversation_id=chat_request.conversation_id
        )

        if "error" in result:
            logger.error(f"Agent service error: {result['error']}")
            # Don't return a 500 error, just return the error as part of the response
            return ChatResponse(
                response=result["response"],
                conversation_id=result["conversation_id"],
                todo_id=result.get("todo_id")
            )

        logger.info(f"Chat request processed successfully for user: {user_id}")
        return ChatResponse(
            response=result["response"],
            conversation_id=result["conversation_id"],
            todo_id=result.get("todo_id")  # This would be populated if a todo was created
        )
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        # Return a graceful response instead of throwing a 500 error
        return ChatResponse(
            response="I'm having trouble processing your request right now. Please try again later.",
            conversation_id=chat_request.conversation_id or str(uuid.uuid4()),
            todo_id=None
        )
    finally:
        # Ensure the session is committed to persist any changes made during the chat
        try:
            session.commit()
        except Exception as commit_error:
            logger.error(f"Error committing session: {str(commit_error)}")
            session.rollback()


class ConversationHistoryResponse(BaseModel):
    conversation_id: str
    messages: list


@router.get("/chat/conversations/{conversation_id}/history", response_model=ConversationHistoryResponse)
def get_conversation_history(
    conversation_id: str,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    try:
        conv_uuid = uuid.UUID(conversation_id)
        conversation = ConversationService.get_conversation_by_id(
            session=session,
            conversation_id=conv_uuid,
            user_id=uuid.UUID(user_id)
        )

        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

        messages = MessageService.get_messages_by_conversation(session, conv_uuid)

        message_list = [
            {
                "id": str(msg.id),
                "role": msg.role.value,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in messages
        ]

        return ConversationHistoryResponse(
            conversation_id=conversation_id,
            messages=message_list
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid conversation ID format")
    except Exception as e:
        logger.error(f"Error retrieving conversation history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve conversation history: {str(e)}")


class UserConversationsResponse(BaseModel):
    conversations: list


@router.get("/chat/conversations", response_model=UserConversationsResponse)
def get_user_conversations(
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id)
):
    try:
        conversations = ConversationService.get_conversations_by_user(
            session=session,
            user_id=uuid.UUID(user_id)
        )

        conversation_list = [
            {
                "id": str(conv.id),
                "title": conv.title,
                "created_at": conv.created_at.isoformat(),
                "updated_at": conv.updated_at.isoformat()
            }
            for conv in conversations
        ]

        return UserConversationsResponse(conversations=conversation_list)
    except Exception as e:
        logger.error(f"Error retrieving user conversations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve user conversations: {str(e)}")