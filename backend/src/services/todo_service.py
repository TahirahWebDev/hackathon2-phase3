from sqlmodel import Session, select
from typing import List, Optional
from ..models.todo import Todo
from ..models.user import User
from ..database import engine  # Import the engine to create new sessions
import uuid


class TodoService:
    @staticmethod
    def create_todo(session: Session, title: str, description: Optional[str], due_date: Optional[str], user_id: uuid.UUID) -> Todo:
        from datetime import datetime
        parsed_due_date = None
        if due_date:
            try:
                parsed_due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
            except ValueError:
                # If parsing fails, try other common formats
                for fmt in ['%Y-%m-%d', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%S.%f']:
                    try:
                        parsed_due_date = datetime.strptime(due_date, fmt)
                        break
                    except ValueError:
                        continue

        todo = Todo(
            title=title,
            description=description,
            due_date=parsed_due_date,
            user_id=user_id
        )
        session.add(todo)
        session.commit()
        session.refresh(todo)
        return todo

    @staticmethod
    def get_todos_by_user(session: Session, user_id: uuid.UUID) -> List[Todo]:
        statement = select(Todo).where(Todo.user_id == user_id)
        results = session.exec(statement)
        return results.all()

    @staticmethod
    def get_todo_by_id(session: Session, todo_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Todo]:
        statement = select(Todo).where(Todo.id == todo_id, Todo.user_id == user_id)
        result = session.exec(statement)
        return result.first()

    @staticmethod
    def update_todo(session: Session, todo_id: uuid.UUID, user_id: uuid.UUID,
                    title: Optional[str] = None, description: Optional[str] = None,
                    due_date: Optional[str] = None, completed: Optional[bool] = None) -> Optional[Todo]:
        from datetime import datetime
        # Get the existing todo
        existing_todo = session.exec(select(Todo).where(Todo.id == todo_id, Todo.user_id == user_id)).first()
        if not existing_todo:
            return None

        # Update the fields
        if title is not None:
            existing_todo.title = title
        if description is not None:
            existing_todo.description = description
        if due_date is not None:
            try:
                parsed_due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
                existing_todo.due_date = parsed_due_date
            except ValueError:
                # If parsing fails, try other common formats
                for fmt in ['%Y-%m-%d', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%S.%f']:
                    try:
                        parsed_due_date = datetime.strptime(due_date, fmt)
                        existing_todo.due_date = parsed_due_date
                        break
                    except ValueError:
                        continue
        if completed is not None:
            existing_todo.completed = completed

        session.add(existing_todo)
        session.commit()
        session.refresh(existing_todo)

        return existing_todo

    @staticmethod
    def delete_todo(session: Session, todo_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        # Get the existing todo
        existing_todo = session.exec(select(Todo).where(Todo.id == todo_id, Todo.user_id == user_id)).first()
        if not existing_todo:
            return {"success": False, "message": "Todo not found"}

        # Store the ID before deletion for the response
        todo_id_str = str(existing_todo.id)

        session.delete(existing_todo)
        session.commit()

        # Verify the deletion by trying to fetch the todo again
        deleted_check = session.exec(select(Todo).where(Todo.id == todo_id, Todo.user_id == user_id)).first()
        if deleted_check is None:
            return {"success": True, "message": "Todo deleted successfully", "id": todo_id_str}
        else:
            return {"success": False, "message": "Todo deletion failed - still exists in DB"}

    @staticmethod
    def toggle_todo_completion(session: Session, todo_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Todo]:
        # Get the existing todo
        existing_todo = session.exec(select(Todo).where(Todo.id == todo_id, Todo.user_id == user_id)).first()
        if not existing_todo:
            return None

        existing_todo.completed = not existing_todo.completed
        session.add(existing_todo)
        session.commit()
        session.refresh(existing_todo)

        return existing_todo