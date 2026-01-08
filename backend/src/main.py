from fastapi import FastAPI
from .api.chat_endpoint import router as chat_router
from .api.auth import router as auth_router
import uvicorn
from .logging_config import setup_logging
from .config import get_settings
from .database import create_db_and_tables

# Setup logging
setup_logging()

# Get settings
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="API for conversational todo management using AI",
    version=settings.app_version
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database tables on startup
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# Include routers
app.include_router(chat_router, prefix="/api/v1", tags=["chat"])
app.include_router(auth_router, prefix="/api/v1", tags=["auth"])

@app.get("/")
def read_root():
    from .logging_config import get_logger
    logger = get_logger(__name__)
    logger.info("Application root endpoint accessed")
    return {"message": settings.app_name}

if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.server_host, port=settings.server_port, reload=True)