from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel, Relationship  # ◄— All imports at the top!

# ==========================================
#               USER SCHEMAS
# ==========================================

# Base User fields
class UserBase(SQLModel):
    username: str = Field(unique=True, index=True)
    email: str = Field(unique=True)

# Validation schema for incoming registration data (Signup input)
class UserCreate(UserBase):
    password: str  

# Validation schema for outgoing user data (API Response output)
class UserRead(UserBase):
    id: int
    created_at: datetime


# ==========================================
#               TASK SCHEMAS
# ==========================================

# Base class sharing common task attributes
# (Defined first so Task can safely inherit from it!)
class TaskBase(SQLModel):
    title: str = Field(index=True)
    description: Optional[str] = None
    is_completed: bool = Field(default=False)

# Validation schema for creating a task (API Input)
class TaskCreate(TaskBase):
    pass  

# Validation schema for reading a task (API Output)
class TaskRead(TaskBase):
    id: int
    created_at: datetime

# Validation schema for updating a task (Everything optional)
class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_completed: Optional[bool] = None


# ==========================================
#          DATABASE TABLE RELATIONS
# ==========================================

# Database Table representation for Users
class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str  
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Links to the Task table rows
    tasks: list["Task"] = Relationship(back_populates="owner")

# Database Table representation for Tasks
class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 1. Foreign Key linking directly to the primary key of the user table
    user_id: int = Field(foreign_key="user.id")

    # 2. Relationship helper object to pull up the owner object easily
    owner: User = Relationship(back_populates="tasks")
