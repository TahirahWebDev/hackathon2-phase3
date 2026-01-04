from typing import Optional
from sqlmodel import Session
from ..models.todo import Todo
from ..models.conversation import Conversation
from ..services.todo_service import TodoService
from ..services.conversation_service import ConversationService
import uuid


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
            # Handle both string and UUID inputs for user_id
            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id
            todo = TodoService.create_todo(
                session=self.session,
                title=title,
                description=description,
                due_date=due_date,
                user_id=user_uuid
            )
            return {
                "id": str(todo.id),
                "title": todo.title,
                "description": todo.description,
                "due_date": todo.due_date.isoformat() if todo.due_date else None,
                "completed": todo.completed,
                "user_id": str(todo.user_id)
            }
        except Exception as e:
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
            # Handle both string and UUID inputs for user_id
            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id
            todos = TodoService.get_todos_by_user(session=self.session, user_id=user_uuid)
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
                return {
                    "id": str(todo.id),
                    "title": todo.title,
                    "description": todo.description,
                    "due_date": todo.due_date.isoformat() if todo.due_date else None,
                    "completed": todo.completed,
                    "user_id": str(todo.user_id)
                }
            else:
                return {"error": "Todo not found or unauthorized"}
        except Exception as e:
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
            # Handle both string and UUID inputs for IDs
            if isinstance(todo_id, str):
                todo_uuid = uuid.UUID(todo_id)
            else:
                todo_uuid = todo_id

            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id

            updated_todo = TodoService.update_todo(
                session=self.session,
                todo_id=todo_uuid,
                user_id=user_uuid,
                title=title,
                description=description,
                due_date=due_date,
                completed=completed
            )
            if updated_todo:
                return {
                    "id": str(updated_todo.id),
                    "title": updated_todo.title,
                    "description": updated_todo.description,
                    "due_date": updated_todo.due_date.isoformat() if updated_todo.due_date else None,
                    "completed": updated_todo.completed,
                    "user_id": str(updated_todo.user_id)
                }
            else:
                return {"error": "Todo not found or unauthorized"}
        except Exception as e:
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
            # Handle both string and UUID inputs for IDs
            if isinstance(todo_id, str):
                todo_uuid = uuid.UUID(todo_id)
            else:
                todo_uuid = todo_id

            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id

            result = TodoService.delete_todo(session=self.session, todo_id=todo_uuid, user_id=user_uuid)

            # The result is already a dictionary from TodoService
            if result.get("success"):
                return {"success": True, "message": "Todo deleted successfully"}
            else:
                return {"error": result.get("message", "Todo not found or unauthorized")}
        except Exception as e:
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
            # Handle both string and UUID inputs for IDs
            if isinstance(todo_id, str):
                todo_uuid = uuid.UUID(todo_id)
            else:
                todo_uuid = todo_id

            if isinstance(user_id, str):
                user_uuid = uuid.UUID(user_id)
            else:
                user_uuid = user_id

            updated_todo = TodoService.toggle_todo_completion(session=self.session, todo_id=todo_uuid, user_id=user_uuid)
            if updated_todo:
                return {
                    "id": str(updated_todo.id),
                    "title": updated_todo.title,
                    "description": updated_todo.description,
                    "due_date": updated_todo.due_date.isoformat() if updated_todo.due_date else None,
                    "completed": updated_todo.completed,
                    "user_id": str(updated_todo.user_id)
                }
            else:
                return {"error": "Todo not found or unauthorized"}
        except Exception as e:
            return {"error": f"Failed to toggle todo completion: {str(e)}"}