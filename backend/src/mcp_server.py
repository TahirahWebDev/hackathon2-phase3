import os
import uuid
from mcp.server.fastmcp import FastMCP
from sqlmodel import Session, create_engine
from .tools.todo_tools import TodoTools

# Initialize FastMCP Server as required by Phase III
mcp = FastMCP("Todo-Assistant-Server")

def get_engine():
    """Get database engine, with fallback to .env file if needed."""
    # Try to get DATABASE_URL from environment
    database_url = os.getenv("DATABASE_URL")

    # If not found, try to load from .env file
    if not database_url:
        from dotenv import load_dotenv
        load_dotenv()
        database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL environment variable is not set")

    return create_engine(database_url)

@mcp.tool()
def add_task(user_id: str, title: str, description: str = None) -> str:
    """Create a new task for a user. Required for Phase III[cite: 453]."""
    engine = get_engine()  # Create engine inside the function
    with Session(engine) as session:
        tools = TodoTools(session)
        result = tools.create_todo(user_id=user_id, title=title, description=description)
        return f"Successfully created task: {result.title}"

@mcp.tool()
def list_tasks(user_id: str, status: str = "all") -> str:
    """Retrieve tasks from the list. Required for Phase III[cite: 458]."""
    engine = get_engine()  # Create engine inside the function
    with Session(engine) as session:
        tools = TodoTools(session)
        tasks = tools.get_todos(user_id=user_id)
        # Add basic filtering logic to match spec [cite: 459]
        if status == "pending":
            tasks = [t for t in tasks if not t.completed]
        elif status == "completed":
            tasks = [t for t in tasks if t.completed]
        return str([{"id": t.id, "title": t.title, "completed": t.completed} for t in tasks])

@mcp.tool()
def delete_task(user_id: str, task_id: str) -> str:
    """Remove a task from the list. Required for Phase III[cite: 462]."""
    engine = get_engine()  # Create engine inside the function
    with Session(engine) as session:
        tools = TodoTools(session)
        tools.delete_todo(user_id=user_id, todo_id=task_id)
        return f"Task {task_id} deleted."

if __name__ == "__main__":
    # Run the MCP server with stdio transport (the default and most common)
    mcp.run(transport="stdio")