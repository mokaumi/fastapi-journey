from contextlib import asynccontextmanager
from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from sqlmodel import Session, select
from database import init_db, get_session
from models import Task, TaskCreate, TaskRead, TaskUpdate, User, UserCreate, UserRead
from auth import hash_password, verify_password, create_access_token, get_current_user
from fastapi.security import OAuth2PasswordRequestForm # ◄— Add this import
from fastapi.responses import RedirectResponse  # ◄— Add this import at the very top!


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Initializing database tables...")
    init_db()
    yield
    print("🛑 Shutting down server...")

app = FastAPI(title="My Mentor App", lifespan=lifespan)

# ==========================================
#               AUTH ENDPOINTS
# ==========================================



# ... keep your lifespan and app initialization the same ...

# --- WELCOME REDIRECT ---
@app.get("/", include_in_schema=False)
def redirect_to_docs():
    # Automatically redirects any root visitors straight to the /docs page
    return RedirectResponse(url="/docs")

# ... keep all your auth and task routes exactly the same ...




@app.post("/signup", response_model=UserRead, status_code=201, tags=["Authentication"])
def signup(user_data: UserCreate, session: Session = Depends(get_session)):
    existing_user = session.exec(select(User).where((User.username == user_data.username) | (User.email == user_data.email))).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")

    db_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hash_password(user_data.password)
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@app.post("/login", tags=["Authentication"])
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), # ◄— Changed this
    session: Session = Depends(get_session)
):
    # OAuth2PasswordRequestForm automatically parses fields into form_data.username and form_data.password
    user = session.exec(select(User).where(User.username == form_data.username)).first()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# ==========================================
#               TASK ENDPOINTS
# ==========================================

# 1. Create a Task linked to the logged-in user
# 1. Update your create_task function in main.py to look exactly like this:
    # Update ONLY your create_task endpoint in main.py:
@app.post("/tasks", response_model=TaskRead, status_code=201, tags=["Tasks"])
def create_task(
    task_data: TaskCreate, 
    session: Session = Depends(get_session),
    current_username: str = Depends(get_current_user)
):
    # 1. Fetch the logged-in user profile row from PostgreSQL
    user = session.exec(select(User).where(User.username == current_username)).first()

    # 2. Extract the incoming request schema data into a clean dictionary
    task_dict = task_data.model_dump()

    # 3. Manually inject the user_id key value into that dictionary
    task_dict["user_id"] = user.id

    # 4. NOW validate the complete package into our database model entity
    db_task = Task.model_validate(task_dict)

    session.add(db_task)     
    session.commit()         
    session.refresh(db_task) 

    return db_task


# 2. Get only the tasks belonging to the logged-in user
@app.get("/tasks", response_model=List[TaskRead], tags=["Tasks"])
def read_tasks(
    session: Session = Depends(get_session),
    current_username: str = Depends(get_current_user)
):
    user = session.exec(select(User).where(User.username == current_username)).first()

    # Filter tasks strictly by the owner's id
    statement = select(Task).where(Task.user_id == user.id)
    results = session.exec(statement)
    return results.all()

# 3. Get a specific task by ID (only if owned by the logged-in user)
@app.get("/tasks/{task_id}", response_model=TaskRead, tags=["Tasks"])
def read_task_by_id(
    task_id: int, 
    session: Session = Depends(get_session),
    current_username: str = Depends(get_current_user)
):
    user = session.exec(select(User).where(User.username == current_username)).first()
    db_task = session.get(Task, task_id)

    if not db_task or db_task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return db_task

# 4. Update a task (only if owned by the logged-in user)
@app.patch("/tasks/{task_id}", response_model=TaskRead, tags=["Tasks"])
def update_task(
    task_id: int, 
    task_data: TaskUpdate, 
    session: Session = Depends(get_session),
    current_username: str = Depends(get_current_user)
):
    user = session.exec(select(User).where(User.username == current_username)).first()
    db_task = session.get(Task, task_id)

    if not db_task or db_task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")

    update_dict = task_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(db_task, key, value)

    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

# 5. Delete a task (only if owned by the logged-in user)
@app.delete("/tasks/{task_id}", status_code=204, tags=["Tasks"])
def delete_task(
    task_id: int, 
    session: Session = Depends(get_session),
    current_username: str = Depends(get_current_user)
):
    user = session.exec(select(User).where(User.username == current_username)).first()
    db_task = session.get(Task, task_id)

    if not db_task or db_task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")

    session.delete(db_task)
    session.commit()
    return None
