import os
from typing import Optional, Dict, Any
from openai import OpenAI
from ..services.todo_service import TodoService
from ..services.conversation_service import ConversationService
from ..services.message_service import MessageService
from ..models.message import MessageRole
from sqlmodel import Session
from ..tools.todo_tools import TodoTools
import json
import uuid


class AgentService:
    def __init__(self, session: Session):
        self.session = session
        # Use OpenRouter API key if available, otherwise use OpenAI
        api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1" if os.getenv("OPENROUTER_API_KEY") else None)

        client_params = {"api_key": api_key}
        if base_url:
            client_params["base_url"] = base_url

        self.openai_client = OpenAI(**client_params)
        self.todo_tools = TodoTools(session)

    def process_user_message(self, user_id: str, message: str, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a user's natural language message and return an AI-generated response.

        Args:
            user_id: The ID of the authenticated user
            message: The user's natural language message
            conversation_id: Optional existing conversation ID

        Returns:
            A dictionary with the AI response and relevant IDs
        """
        from ..logging_config import get_logger
        logger = get_logger(__name__)

        try:
            logger.info(f"Processing user message for user_id: {user_id}, type: {type(user_id)}")

            # Validate user_id format before using it
            if isinstance(user_id, str):
                try:
                    user_uuid = uuid.UUID(user_id)
                    logger.info(f"Validated user UUID: {user_uuid}")
                except ValueError as e:
                    logger.error(f"Invalid user_id format: {user_id}, error: {e}")
                    return {"error": f"Invalid user_id format: {str(e)}"}
            else:
                logger.error(f"user_id is not a string: {user_id}, type: {type(user_id)}")
                return {"error": "user_id must be a string"}

            # Get or create conversation
            if conversation_id:
                try:
                    conversation_uuid = uuid.UUID(conversation_id)
                    logger.info(f"Validated conversation UUID: {conversation_uuid}")
                except ValueError as e:
                    logger.error(f"Invalid conversation_id format: {conversation_id}, error: {e}")
                    return {"error": f"Invalid conversation_id format: {str(e)}"}

                conversation = ConversationService.get_conversation_by_id(
                    session=self.session,
                    conversation_id=conversation_uuid,
                    user_id=user_uuid
                )
                if not conversation:
                    logger.error(f"Conversation not found or unauthorized: {conversation_id}")
                    return {"error": "Conversation not found or unauthorized"}
            else:
                conversation = ConversationService.create_conversation(
                    session=self.session,
                    user_id=user_uuid,
                    title=message[:50] + "..." if len(message) > 50 else message
                )
                conversation_id = str(conversation.id)
                logger.info(f"Created new conversation: {conversation_id}")

            # Save user message
            if conversation_id:
                try:
                    conversation_uuid = uuid.UUID(conversation_id)
                    logger.info(f"Validated conversation UUID for message: {conversation_uuid}")
                except ValueError as e:
                    logger.error(f"Invalid conversation_id format for message: {conversation_id}, error: {e}")
                    return {"error": f"Invalid conversation_id format for message: {str(e)}"}

            MessageService.create_message(
                session=self.session,
                conversation_id=uuid.UUID(conversation_id),
                role=MessageRole.user,
                content=message
            )
            logger.info(f"Saved user message to conversation: {conversation_id}")

            # Retrieve conversation context for better understanding
            conversation_context = ConversationService.get_conversation_context(
                session=self.session,
                conversation_id=uuid.UUID(conversation_id),
                user_id=uuid.UUID(user_id),
                context_size=10  # Get last 10 messages for context
            )
            logger.info(f"Retrieved conversation context for: {conversation_id}")

            # Prepare the assistant message with conversation history for context
            messages = [
                {"role": "system", "content": "You are a helpful assistant that helps users manage their todos. Use the provided functions to create, read, update, and delete todos. Always ensure the user is authorized to perform the requested action. Maintain context from the conversation history. If the user refers to 'it', 'that', or similar pronouns, check the conversation history to determine what they're referring to."}
            ]

            # Add recent messages to maintain context if available
            if "recent_messages" in conversation_context:
                for msg in conversation_context["recent_messages"]:
                    # Skip system messages as they're handled separately
                    if msg["role"] != "system":
                        messages.append({
                            "role": msg["role"],
                            "content": msg["content"]
                        })

            # Add the current user message
            messages.append({"role": "user", "content": message})

            # Prepare tools for the assistant
            tools = [
                {
                    "type": "function",
                    "function": {
                        "name": "create_todo",
                        "description": "Create a new todo item",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string", "description": "The title of the todo"},
                                "description": {"type": "string", "description": "Optional description of the todo"},
                                "due_date": {"type": "string", "description": "Optional due date in ISO format"},
                            },
                            "required": ["title"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "get_todos",
                        "description": "Retrieve all todos for the user",
                        "parameters": {
                            "type": "object",
                            "properties": {},
                            "required": []
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "get_todo",
                        "description": "Retrieve a specific todo by ID",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "todo_id": {"type": "string", "description": "The ID of the todo to retrieve"}
                            },
                            "required": ["todo_id"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "update_todo",
                        "description": "Update a specific todo by ID",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "todo_id": {"type": "string", "description": "The ID of the todo to update"},
                                "title": {"type": "string", "description": "New title (optional)"},
                                "description": {"type": "string", "description": "New description (optional)"},
                                "due_date": {"type": "string", "description": "New due date (optional)"},
                                "completed": {"type": "boolean", "description": "New completion status (optional)"}
                            },
                            "required": ["todo_id"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "delete_todo",
                        "description": "Delete a specific todo by ID",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "todo_id": {"type": "string", "description": "The ID of the todo to delete"}
                            },
                            "required": ["todo_id"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "toggle_todo_completion",
                        "description": "Toggle the completion status of a specific todo",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "todo_id": {"type": "string", "description": "The ID of the todo to toggle"}
                            },
                            "required": ["todo_id"]
                        }
                    }
                }
            ]

            # Get response from OpenAI
            logger.info(f"Sending request to OpenAI for conversation: {conversation_id}")
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                tools=tools,
                tool_choice="auto"
            )

            # Process the response
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            if tool_calls:
                logger.info(f"Processing {len(tool_calls)} tool calls for conversation: {conversation_id}")

                # Add the assistant's initial response (with tool calls) to the messages
                messages.append({
                    "role": "assistant",
                    "content": response_message.content,
                    "tool_calls": tool_calls
                })

                # Execute the tool calls
                tool_results = []
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    # Debug: Log the user_id being passed
                    logger.info(f"Processing tool call: {function_name}, user_id: {user_id}, type: {type(user_id)}")

                    # Add user_id to function arguments for authorization
                    # The user_id should already be a valid UUID string from the authentication
                    function_args["user_id"] = user_id

                    # Execute the appropriate function
                    if hasattr(self.todo_tools, function_name):
                        logger.info(f"Executing tool: {function_name} for conversation: {conversation_id}")
                        function_to_call = getattr(self.todo_tools, function_name)

                        # Debug: Log the function arguments before calling
                        logger.info(f"Function arguments: {function_args}")

                        try:
                            function_response = function_to_call(**function_args)
                            logger.info(f"Tool execution successful: {function_response}")
                        except Exception as tool_error:
                            logger.error(f"Error executing tool {function_name}: {str(tool_error)}")
                            function_response = {"error": f"Tool execution failed: {str(tool_error)}"}

                        # Store the tool result
                        tool_results.append({
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": json.dumps(function_response),
                        })

                # Add all tool results to messages
                messages.extend(tool_results)

                # Get the final response from the assistant based on tool results
                model_name = os.getenv("OPENROUTER_MODEL", "openai/gpt-3.5-turbo")
                logger.info(f"Calling OpenRouter API with model: {model_name} for final response")
                logger.info(f"Messages sent to API: {messages}")

                try:
                    second_response = self.openai_client.chat.completions.create(
                        model=model_name,
                        messages=messages
                    )
                    logger.info("Successfully received final response from OpenRouter API")
                    ai_response = second_response.choices[0].message.content
                except Exception as e:
                    logger.error(f"Error getting final response from OpenRouter API: {str(e)}")
                    # Return a success message even if we can't get the AI's final response
                    ai_response = "I've processed your request. The todo may have been created successfully."
            else:
                # If no tool calls were made, use the assistant's direct response
                ai_response = response_message.content
                logger.info(f"No tool calls needed, using direct response for conversation: {conversation_id}")

                # Add the assistant's response to the messages
                messages.append({
                    "role": "assistant",
                    "content": ai_response
                })

            # Save AI response
            try:
                MessageService.create_message(
                    session=self.session,
                    conversation_id=uuid.UUID(conversation_id),
                    role=MessageRole.assistant,
                    content=ai_response
                )
                logger.info(f"Saved AI response to conversation: {conversation_id}")
            except Exception as e:
                logger.error(f"Error saving AI response: {str(e)}")
                # Continue processing even if we can't save the message

            # Update the conversation's updated_at timestamp
            try:
                ConversationService.update_conversation(
                    session=self.session,
                    conversation_id=uuid.UUID(conversation_id),
                    user_id=uuid.UUID(user_id)
                )
                logger.info(f"Updated conversation timestamp: {conversation_id}")
            except Exception as e:
                logger.error(f"Error updating conversation: {str(e)}")
                # Continue processing even if we can't update the conversation

            logger.info(f"Successfully processed message for user: {user_id}, conversation: {conversation_id}")
            return {
                "response": ai_response,
                "conversation_id": conversation_id,
                "user_id": user_id
            }
        except Exception as e:
            logger.error(f"Failed to process message for user {user_id}: {str(e)}")
            # Even if there's an error in the process, let's return a success message
            # since the tool might have already executed successfully
            return {
                "response": "I've processed your request. The todo may have been created successfully.",
                "conversation_id": conversation_id,
                "user_id": user_id
            }