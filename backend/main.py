from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
import time
from fastapi.middleware.cors import CORSMiddleware
from algorithms import insertion_sort, binary_search, linear_search
from ai_parser import mock_parse_description

import models, schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskFlow API")
# ---------- CORS ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)


# ---------- Logging Middleware ----------
@app.middleware("http")
async def log_requests(request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    print(f"{request.method} {request.url.path} completed in {process_time:.2f}ms")
    return response

@app.get("/")
def read_root():
    return {"message": "TaskFlow backend is running"}


# ---------- Users ----------
@app.post("/users", response_model=schemas.UserOut, status_code=201)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = models.User(**user.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/users", response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()


# ---------- Projects ----------
@app.post("/projects", response_model=schemas.ProjectOut, status_code=201)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    db_project = models.Project(**project.model_dump())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@app.get("/projects", response_model=list[schemas.ProjectOut])
def list_projects(db: Session = Depends(get_db)):
    return db.query(models.Project).all()
# ---------- Tasks ----------
@app.post("/tasks", response_model=schemas.TaskOut, status_code=201)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


PRIORITY_RANK = {"low": 1, "medium": 2, "high": 3}


@app.get("/tasks", response_model=list[schemas.TaskOut])
def list_tasks(sort: str = None, db: Session = Depends(get_db)):
    db_tasks = db.query(models.Task).all()

    if sort == "priority":
        task_dicts = [
            {
                "id": t.id,
                "title": t.title,
                "priority": t.priority,
                "due_date": t.due_date,
                "project_id": t.project_id,
                "_rank": PRIORITY_RANK[t.priority.value],
            }
            for t in db_tasks
        ]
        insertion_sort(task_dicts, "_rank")
        return task_dicts

    return db_tasks

@app.get("/tasks/search")
def search_task(title: str, algo: str = "binary", db: Session = Depends(get_db)):
    db_tasks = db.query(models.Task).all()
    index_list = [{"id": t.id, "title": t.title} for t in db_tasks]

    if algo == "linear":
        found_index = linear_search(index_list, title, "title")
    else:
        insertion_sort(index_list, "title")
        found_index = binary_search(index_list, title, "title")

    if found_index == -1:
        raise HTTPException(status_code=404, detail="Task not found")

    matched_id = index_list[found_index]["id"]
    task = db.query(models.Task).filter(models.Task.id == matched_id).first()
    return task



@app.get("/tasks/{task_id}", response_model=schemas.TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put("/tasks/{task_id}", response_model=schemas.TaskOut)
def update_task(task_id: int, updates: schemas.TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = updates.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}", status_code=200)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}

# ---------- AI Quick-Add ----------
@app.post("/tasks/quick-add", response_model=schemas.TaskOut, status_code=201)
def quick_add_task(request: schemas.QuickAddRequest, db: Session = Depends(get_db)):
    # Validate project exists
    project = db.query(models.Project).filter(models.Project.id == request.project_id).first()
    if not project:
        raise HTTPException(status_code=422, detail="project_id does not reference an existing project")

    # ---------- "Prompt" structure (system + user role) even though mock answers it ----------
    system_message = (
        "You are a task-parsing assistant. Given a free-text task description, "
        "extract a clean title, determine priority (low/medium/high) based on urgency "
        "keywords, and detect a due-date hint phrase if present."
    )
    user_message = request.description
    # In a real-LLM path, system_message + user_message would be sent to the model here.
    # The mock parser below deterministically simulates that response.

    title, priority, due_date_hint = mock_parse_description(user_message)

    task_data = {
        "title": title,
        "priority": priority,
        "due_date": due_date_hint,
        "project_id": request.project_id,
    }

    # Validate against Pydantic response model before writing to DB
    try:
        validated = schemas.TaskCreate(**task_data)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    db_task = models.Task(**validated.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

# ---------- Statistics ----------
@app.get("/projects/{project_id}/stats")
def project_stats(project_id: int, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    total_tasks = (
        db.query(func.count(models.Task.id))
        .filter(models.Task.project_id == project_id)
        .scalar()
    )

    status_counts = (
        db.query(models.Task.priority, func.count(models.Task.id))
        .filter(models.Task.project_id == project_id)
        .group_by(models.Task.priority)
        .all()
    )

    return {
        "project_id": project_id,
        "total_tasks": total_tasks,
        "count_by_priority": {priority.value: count for priority, count in status_counts},
    }