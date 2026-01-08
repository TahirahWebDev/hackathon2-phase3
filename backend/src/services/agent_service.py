import os
import json
import uuid
from typing import Optional, Dict, Any
from openai import OpenAI
from sqlmodel import Session
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import the TodoTools directly as fallback
from ..tools.todo_tools import TodoTools
from .context7_service import context7_service

class AgentService:
    def __init__(self, session: Session):
        self.session = session

        # Determine which API to use based on environment variables
        openrouter_key = os.getenv("OPENROUTER_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        if openrouter_key:
            # Use OpenRouter
            self.client = OpenAI(
                api_key=openrouter_key,
                base_url="https://openrouter.ai/api/v1"
            )
            self.model = os.getenv("OPENROUTER_MODEL", "openai/gpt-3.5-turbo")
        elif openai_key:
            # Fallback to OpenAI
            self.client = OpenAI(api_key=openai_key)
            self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        else:
            # Default to OpenRouter with a placeholder (will fail, but allows instantiation)
            self.client = OpenAI(
                api_key="sk-or-v1-placeholder-key-for-initialization",
                base_url="https://openrouter.ai/api/v1"
            )
            self.model = "openai/gpt-3.5-turbo"

    async def process_user_message(self, user_id: str, message: str, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        # Define the tools that would be available
        available_tools = [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Create a new task for a user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "The task title"},
                            "description": {"type": "string", "description": "The task description"}
                        },
                        "required": ["title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "Retrieve tasks from the list",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "status": {"type": "string", "description": "Filter by status: all, pending, or completed"}
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Remove a task from the list. The task_id can be the actual UUID, a number representing the position in the list (e.g., '1', '2', etc.), or a partial title of the task. The AI should automatically determine the correct task to delete based on the user's request.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "string", "description": "The task ID to delete. This can be the actual UUID, a number representing the position in the list (e.g., '1', '2', etc.), or a partial title of the task. The AI should automatically determine this from the user's request without asking the user for the ID."}
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update a task for a user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "string", "description": "The task ID to update"},
                            "title": {"type": "string", "description": "The new title for the task (optional)"},
                            "description": {"type": "string", "description": "The new description for the task (optional)"},
                            "completed": {"type": "boolean", "description": "The new completion status for the task (optional)"}
                        },
                        "required": ["task_id"]
                    }
                }
            }
        ]

        # Check if the message contains a request for documentation or library information
        message_lower = message.lower()
        if any(keyword in message_lower for keyword in ["documentation", "library", "api", "how to", "help with", "learn about"]):
            # Add Context7 tools for documentation lookup
            available_tools.extend([
                {
                    "type": "function",
                    "function": {
                        "name": "search_documentation",
                        "description": "Search documentation using Context7 API",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "query": {"type": "string", "description": "The search query for documentation"}
                            },
                            "required": ["query"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "get_library_docs",
                        "description": "Get documentation for a specific library and topic using Context7 API",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "library_id": {"type": "string", "description": "The ID of the library (e.g., '/vercel/next.js/v15.0.0')"},
                                "topic": {"type": "string", "description": "The topic to get documentation for (e.g., 'server-actions')"}
                            },
                            "required": ["library_id", "topic"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "resolve_library_id",
                        "description": "Resolve a library name to its ID using Context7 API",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "library_name": {"type": "string", "description": "The name of the library (e.g., 'Next.js', 'FastAPI', 'SQLModel')"}
                            },
                            "required": ["library_name"]
                        }
                    }
                }
            ])

        try:
            # Call the appropriate client with the defined tools
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that helps users manage their todos. You can create, list, update, and delete todos. When a user asks to delete a task by position (like 'delete the 2nd task') or by partial title, you should automatically determine the correct task ID without asking the user for it. You can also search documentation using Context7 API when users ask about libraries, APIs, or how-to questions. Always respond in a friendly and helpful way."},
                    {"role": "user", "content": message}
                ],
                tools=available_tools,
                tool_choice="auto"
            )

            # Handle tool calls if any
            tool_calls = response.choices[0].message.tool_calls
            if tool_calls:
                # Process each tool call and collect results
                tool_results = []

                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    try:
                        # Execute the tool call directly using appropriate service
                        if function_name == "add_task":
                            todo_tools = TodoTools(self.session)
                            result = todo_tools.create_todo(
                                user_id=user_id,  # Use the authenticated user_id
                                title=function_args.get("title"),
                                description=function_args.get("description")
                            )
                        elif function_name == "list_tasks":
                            todo_tools = TodoTools(self.session)
                            status = function_args.get("status", "all")

                            todos = todo_tools.get_todos(user_id=user_id)  # Use the authenticated user_id

                            # Apply status filter
                            if status == "pending":
                                todos = [t for t in todos if not t.get("completed", False)]
                            elif status == "completed":
                                todos = [t for t in todos if t.get("completed", False)]

                            result = todos
                        elif function_name == "delete_task":
                            todo_tools = TodoTools(self.session)
                            result = todo_tools.delete_todo(
                                todo_id=function_args.get("task_id"),
                                user_id=user_id  # Use the authenticated user_id
                            )
                        elif function_name == "update_task":
                            todo_tools = TodoTools(self.session)
                            # Extract the update parameters
                            update_data = {}
                            if "title" in function_args:
                                update_data["title"] = function_args["title"]
                            if "description" in function_args:
                                update_data["description"] = function_args["description"]
                            if "completed" in function_args:
                                update_data["completed"] = function_args["completed"]

                            result = todo_tools.update_todo(
                                todo_id=function_args.get("task_id"),
                                user_id=user_id,  # Use the authenticated user_id
                                **update_data
                            )
                        elif function_name == "search_documentation":
                            result = await context7_service.search_documentation(
                                query=function_args.get("query", "")
                            )
                        elif function_name == "get_library_docs":
                            result = await context7_service.get_library_docs(
                                library_id=function_args.get("library_id", ""),
                                topic=function_args.get("topic", "")
                            )
                        elif function_name == "resolve_library_id":
                            result = await context7_service.resolve_library_id(
                                library_name=function_args.get("library_name", "")
                            )
                        else:
                            result = {"error": f"Unknown function: {function_name}"}
                    except Exception as tool_error:
                        logger.error(f"Error executing tool {function_name}: {str(tool_error)}")
                        result = {"error": f"Error executing tool {function_name}: {str(tool_error)}"}

                    # Add the result to tool_results
                    tool_results.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "content": json.dumps(result)
                    })

                # Create the complete conversation for the final API call
                # Include the original user message, the assistant's tool call response, and the tool results
                messages = [
                    {"role": "user", "content": message},
                    # Include the assistant's original response that contained the tool calls
                    {"role": "assistant", "content": response.choices[0].message.content or "", "tool_calls": response.choices[0].message.tool_calls}
                ]

                # Add each tool result to the conversation
                for tool_result in tool_results:
                    messages.append(tool_result)

                # Make a final call to get the AI's response based on tool results
                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages
                    # Don't include tools in the follow-up call to avoid recursive tool calls
                )

                response = final_response

            # Return the final response
            final_message = response.choices[0].message
            response_text = final_message.content if final_message.content else "I processed your request using available tools."

            return {
                "response": response_text,
                "conversation_id": conversation_id or str(uuid.uuid4()),
                "user_id": user_id
            }
        except Exception as e:
            # Log the error for debugging
            logger.error(f"Error in process_user_message: {str(e)}")
            return {
                "error": f"Agent service error: {str(e)}",
                "response": "There was an issue processing your request. I'm here to help you manage your todos.",
                "conversation_id": conversation_id or str(uuid.uuid4()),
                "user_id": user_id
            }