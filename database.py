import os
from sqlmodel import SQLModel, create_engine, Session
from models import Task, User  # Ensures models are registered

# Look for the DATABASE_URL environment variable provided by Docker.
# Fallback to our local hardcoded URL if running manually outside Docker.
LOCAL_FALLBACK = "postgresql://postgres:mysecretpassword@localhost:5432/mentor_db"
DATABASE_URL = os.getenv("DATABASE_URL", LOCAL_FALLBACK)

engine = create_engine(DATABASE_URL, echo=True)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
