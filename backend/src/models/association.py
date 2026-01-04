from sqlalchemy import Column, ForeignKey, Table
import uuid

# Association table for the many-to-many relationship between Conversation and Todo
conversation_todos = Table(
    "conversation_todos",
    Column("conversation_id", 
           ForeignKey("conversations.id"), 
           primary_key=True, 
           default=uuid.uuid4),
    Column("todo_id", 
           ForeignKey("todos.id"), 
           primary_key=True, 
           default=uuid.uuid4),
)