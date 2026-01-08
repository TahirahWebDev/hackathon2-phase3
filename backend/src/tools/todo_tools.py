from typing import Optional
from sqlmodel import Session
from ..models.todo import Todo
from ..models.conversation import Conversation
from ..services.todo_service import TodoService
from ..services.conversation_service import ConversationService
from ..database import engine  # Import engine to create independent sessions
import uuid
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TodoTools:
    def __init__(self, session: Session):
        self.session = session

    def create_todo(self, title: str, description: Optional[str] = None, due_date: Optional[str] = None, user_id: str = None) -> dict:
        """
        Create a new todo item.

        Args:
            title: The title of the todo
            description: Optional description of the todo
            due_date: Optional due date in ISO format
            user_id: The ID of the user creating the todo

        Returns:
            A dictionary with the created todo's ID and details
        """
        try:
            logger.info(f"Creating todo for user: {user_id}")
            # Handle both string and UUID inputs for user_id
            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id

            # For write operations (create), use a separate session to ensure commit
            with Session(engine) as write_session:
                todo = TodoService.create_todo(
                    session=write_session,
                    title=title,
                    description=description,
                    due_date=due_date,
                    user_id=user_uuid
                )
                logger.info(f"Successfully created todo: {todo.id}")
                return {
                    "id": str(todo.id),
                    "title": todo.title,
                    "description": todo.description,
                    "due_date": todo.due_date.isoformat() if todo.due_date else None,
                    "completed": todo.completed,
                    "user_id": str(todo.user_id)
                }
        except Exception as e:
            logger.error(f"Error creating todo: {str(e)}")
            return {"error": f"Failed to create todo: {str(e)}"}

    def get_todos(self, user_id: str = None) -> list:
        """
        Retrieve all todos for a user.

        Args:
            user_id: The ID of the user whose todos to retrieve

        Returns:
            A list of todo dictionaries
        """
        try:
            logger.info(f"Retrieving todos for user: {user_id}")
            # Handle both string and UUID inputs for user_id
            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id
            todos = TodoService.get_todos_by_user(session=self.session, user_id=user_uuid)
            logger.info(f"Found {len(todos)} todos for user: {user_id}")
            return [
                {
                    "id": str(todo.id),
                    "title": todo.title,
                    "description": todo.description,
                    "due_date": todo.due_date.isoformat() if todo.due_date else None,
                    "completed": todo.completed,
                    "user_id": str(todo.user_id)
                }
                for todo in todos
            ]
        except Exception as e:
            logger.error(f"Error retrieving todos: {str(e)}")
            return [{"error": f"Failed to retrieve todos: {str(e)}"}]

    def get_todo(self, todo_id: str, user_id: str = None) -> dict:
        """
        Retrieve a specific todo by ID.

        Args:
            todo_id: The ID of the todo to retrieve
            user_id: The ID of the user (for authorization)

        Returns:
            A dictionary with the todo's details
        """
        try:
            logger.info(f"Retrieving todo {todo_id} for user: {user_id}")
            # Handle both string and UUID inputs for IDs
            if isinstance(todo_id, str):
                todo_uuid = uuid.UUID(todo_id)
            else:
                todo_uuid = todo_id

            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id

            todo = TodoService.get_todo_by_id(session=self.session, todo_id=todo_uuid, user_id=user_uuid)
            if todo:
                logger.info(f"Successfully retrieved todo: {todo.id}")
                return {
                    "id": str(todo.id),
                    "title": todo.title,
                    "description": todo.description,
                    "due_date": todo.due_date.isoformat() if todo.due_date else None,
                    "completed": todo.completed,
                    "user_id": str(todo.user_id)
                }
            else:
                logger.warning(f"Todo {todo_id} not found for user: {user_id}")
                return {"error": "Todo not found or unauthorized"}
        except Exception as e:
            logger.error(f"Error retrieving todo {todo_id}: {str(e)}")
            return {"error": f"Failed to retrieve todo: {str(e)}"}

    def update_todo(self, todo_id: str, title: Optional[str] = None, description: Optional[str] = None,
                    due_date: Optional[str] = None, completed: Optional[bool] = None, user_id: str = None) -> dict:
        """
        Update a specific todo by ID.

        Args:
            todo_id: The ID of the todo to update
            title: New title (optional)
            description: New description (optional)
            due_date: New due date (optional)
            completed: New completion status (optional)
            user_id: The ID of the user (for authorization)

        Returns:
            A dictionary with the updated todo's details
        """
        try:
            logger.info(f"Updating todo {todo_id} for user: {user_id}")
            # Handle both string and UUID inputs for IDs
            if isinstance(todo_id, str):
                todo_uuid = uuid.UUID(todo_id)
            else:
                todo_uuid = todo_id

            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id

            # For write operations (update), use a separate session to ensure commit
            with Session(engine) as write_session:
                updated_todo = TodoService.update_todo(
                    session=write_session,
                    todo_id=todo_uuid,
                    user_id=user_uuid,
                    title=title,
                    description=description,
                    due_date=due_date,
                    completed=completed
                )
                if updated_todo:
                    logger.info(f"Successfully updated todo: {updated_todo.id}")
                    return {
                        "id": str(updated_todo.id),
                        "title": updated_todo.title,
                        "description": updated_todo.description,
                        "due_date": updated_todo.due_date.isoformat() if updated_todo.due_date else None,
                        "completed": updated_todo.completed,
                        "user_id": str(updated_todo.user_id)
                    }
                else:
                    logger.warning(f"Todo {todo_id} not found for user: {user_id}")
                    return {"error": "Todo not found or unauthorized"}
        except Exception as e:
            logger.error(f"Error updating todo {todo_id}: {str(e)}")
            return {"error": f"Failed to update todo: {str(e)}"}

    def delete_todo(self, todo_id: str, user_id: str = None) -> dict:
        """
        Delete a specific todo by ID.

        Args:
            todo_id: The ID of the todo to delete
            user_id: The ID of the user (for authorization)

        Returns:
            A dictionary indicating success or failure
        """
        try:
            logger.info(f"Deleting todo {todo_id} for user: {user_id}")

            # Handle both string and UUID inputs for IDs
            if isinstance(todo_id, str):
                # Check if it's a valid UUID string
                try:
                    todo_uuid = uuid.UUID(todo_id)
                except ValueError:
                    # If it's not a valid UUID, it might be an index or partial identifier
                    # First, try to get all todos for the user to see if it's an index
                    todos = self.get_todos(user_id=user_id)

                    # Check if todo_id is a number that corresponds to a todo index
                    if todo_id.isdigit():
                        index = int(todo_id) - 1  # Convert to 0-based index
                        if 0 <= index < len(todos):
                            # Get the actual UUID of the todo at that index
                            todo_uuid = uuid.UUID(todos[index]["id"])
                        else:
                            return {"error": f"Todo index {todo_id} is out of range. You have {len(todos)} todos."}
                    else:
                        # Try to find a todo with a similar title
                        matching_todo = None
                        for todo in todos:
                            if todo_id.lower() in todo["title"].lower():
                                matching_todo = todo
                                break

                        if matching_todo:
                            todo_uuid = uuid.UUID(matching_todo["id"])
                        else:
                            return {"error": f"No todo found matching '{todo_id}'"}
            else:
                todo_uuid = todo_id

            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id

            # For write operations (delete, update), use a separate session to ensure commit
            with Session(engine) as write_session:
                result = TodoService.delete_todo(session=write_session, todo_id=todo_uuid, user_id=user_uuid)

                logger.info(f"Delete result for todo {todo_uuid}: {result}")
                # The result is already a dictionary from TodoService
                if result.get("success"):
                    # The deletion has already been committed in the separate session
                    return {"success": True, "message": f"Todo '{result.get('id', str(todo_uuid))}' deleted successfully"}
                else:
                    return {"error": result.get("message", "Todo not found or unauthorized")}
        except Exception as e:
            logger.error(f"Error deleting todo {todo_id}: {str(e)}")
            return {"error": f"Failed to delete todo: {str(e)}"}

    def toggle_todo_completion(self, todo_id: str, user_id: str = None) -> dict:
        """
        Toggle the completion status of a specific todo.

        Args:
            todo_id: The ID of the todo to toggle
            user_id: The ID of the user (for authorization)

        Returns:
            A dictionary with the updated todo's details
        """
        try:
            logger.info(f"Toggling completion for todo {todo_id} for user: {user_id}")
            # Handle both string and UUID inputs for IDs
            if isinstance(todo_id, str):
                todo_uuid = uuid.UUID(todo_id)
            else:
                todo_uuid = todo_id

            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id

            # For write operations (toggle), use a separate session to ensure commit
            with Session(engine) as write_session:
                updated_todo = TodoService.toggle_todo_completion(session=write_session, todo_id=todo_uuid, user_id=user_uuid)
                if updated_todo:
                    logger.info(f"Successfully toggled completion for todo: {updated_todo.id}")
                    return {
                        "id": str(updated_todo.id),
                        "title": updated_todo.title,
                        "description": updated_todo.description,
                        "due_date": updated_todo.due_date.isoformat() if updated_todo.due_date else None,
                        "completed": updated_todo.completed,
                        "user_id": str(updated_todo.user_id)
                    }
                else:
                    logger.warning(f"Todo {todo_id} not found for user: {user_id}")
                    return {"error": "Todo not found or unauthorized"}
        except Exception as e:
            logger.error(f"Error toggling todo completion {todo_id}: {str(e)}")
            return {"error": f"Failed to toggle todo completion: {str(e)}"}