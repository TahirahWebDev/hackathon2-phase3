from fastapi import APIRouter, Depends, HTTPException, status, Path, Security
from sqlmodel import Session
from typing import List
from ..database import get_session
from ..models.todo import Todo
from ..services.todo_service import TodoService
from ..api.auth import get_current_user_id  # Use the auth module's function
from ..api.models.responses import TodoResponse
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

class TodoCreateRequest(BaseModel):
    title: str
    description: str = None
    completed: bool = False


class TodoUpdateRequest(BaseModel):
    title: str = None
    description: str = None
    completed: bool = None


@router.get("", response_model=List[TodoResponse])
def get_todos(
    session: Session = Depends(get_session),
    current_user_id: str = Depends(get_current_user_id)
):
    import uuid
    user_uuid = uuid.UUID(current_user_id)
    todos = TodoService.get_todos_by_user(session, user_uuid)
    # Convert Todo objects to dictionaries with string IDs for proper serialization
    return [
        {
            "id": str(todo.id),
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed,
            "user_id": str(todo.user_id),
            "created_at": todo.created_at,
            "updated_at": todo.updated_at
        }
        for todo in todos
    ]


@router.post("", response_model=TodoResponse)
def create_todo(
    request: TodoCreateRequest,
    session: Session = Depends(get_session),
    current_user_id: str = Depends(get_current_user_id)
):
    import uuid
    print(f"Creating todo for user: {current_user_id}")
    print(f"Request data: {request}")

    try:
        user_uuid = uuid.UUID(current_user_id)
        print(f"Converted user UUID: {user_uuid}")

        todo = TodoService.create_todo(
            session=session,
            title=request.title,
            description=request.description,
            due_date=None,  # due_date is optional
            user_id=user_uuid
        )
        print(f"Created todo: {todo}")
        # Convert Todo object to dictionary with string IDs for proper serialization
        return {
            "id": str(todo.id),
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed,
            "user_id": str(todo.user_id),
            "created_at": todo.created_at,
            "updated_at": todo.updated_at
        }
    except Exception as e:
        print(f"Error creating todo: {str(e)}")
        import traceback
        traceback.print_exc()
        raise e


@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(
    todo_id: str = Path(..., title="The ID of the todo"),
    session: Session = Depends(get_session),
    current_user_id: str = Depends(get_current_user_id)
):
    import uuid
    user_uuid = uuid.UUID(current_user_id)
    todo = TodoService.get_todo_by_id(session, uuid.UUID(todo_id), user_uuid)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    # Convert Todo object to dictionary with string IDs for proper serialization
    return {
        "id": str(todo.id),
        "title": todo.title,
        "description": todo.description,
        "completed": todo.completed,
        "user_id": str(todo.user_id),
        "created_at": todo.created_at,
        "updated_at": todo.updated_at
    }


@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(
    request: TodoUpdateRequest,
    todo_id: str = Path(..., title="The ID of the todo"),
    session: Session = Depends(get_session),
    current_user_id: str = Depends(get_current_user_id)
):
    import uuid
    user_uuid = uuid.UUID(current_user_id)
    todo = TodoService.update_todo(
        session=session,
        todo_id=uuid.UUID(todo_id),
        user_id=user_uuid,
        title=request.title,
        description=request.description,
        due_date=None,  # due_date is optional
        completed=request.completed
    )
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    # Convert Todo object to dictionary with string IDs for proper serialization
    return {
        "id": str(todo.id),
        "title": todo.title,
        "description": todo.description,
        "completed": todo.completed,
        "user_id": str(todo.user_id),
        "created_at": todo.created_at,
        "updated_at": todo.updated_at
    }


@router.patch("/{todo_id}/toggle", response_model=TodoResponse)
def toggle_todo(
    todo_id: str = Path(..., title="The ID of the todo"),
    session: Session = Depends(get_session),
    current_user_id: str = Depends(get_current_user_id)
):
    import uuid
    user_uuid = uuid.UUID(current_user_id)
    todo = TodoService.toggle_todo_completion(session, uuid.UUID(todo_id), user_uuid)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    # Convert Todo object to dictionary with string IDs for proper serialization
    return {
        "id": str(todo.id),
        "title": todo.title,
        "description": todo.description,
        "completed": todo.completed,
        "user_id": str(todo.user_id),
        "created_at": todo.created_at,
        "updated_at": todo.updated_at
    }


@router.delete("/{todo_id}")
def delete_todo(
    todo_id: str = Path(..., title="The ID of the todo"),
    session: Session = Depends(get_session),
    current_user_id: str = Depends(get_current_user_id)
):
    import uuid
    user_uuid = uuid.UUID(current_user_id)
    result = TodoService.delete_todo(session, uuid.UUID(todo_id), user_uuid)
    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["message"]
        )
    return {"message": result["message"]}