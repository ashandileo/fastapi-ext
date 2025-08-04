from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from scalar_fastapi import get_scalar_api_reference
from sqlmodel import Session, select

from app.database import Task, TaskCreate, TaskRead, TaskUpdate, get_db_session
from app.settings import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url=settings.DOC_URL,
    redoc_url=settings.REDOC_URL,
    description="A simple Todo List API with FastAPI and Scalar integration",
)


@app.get("/")
def read_root():
    """Welcome endpoint"""
    return {"message": "🚀 Todo List API is running!", "docs": "/scalar"}


@app.get("/tasks", response_model=List[TaskRead])
def get_tasks(completed: Optional[bool] = None, db: Session = Depends(get_db_session)):
    """Get all tasks with optional filter by completion status"""
    query = select(Task)

    if completed is not None:
        query = query.where(Task.is_completed == completed)

    return db.exec(query).all()


@app.post("/tasks", response_model=TaskRead)
def create_task(task: TaskCreate, db: Session = Depends(get_db_session)):
    """Create a new task"""
    db_task = Task(name=task.name, deadline=task.deadline)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@app.get("/tasks/{task_id}", response_model=TaskRead)
def get_task(task_id: int, db: Session = Depends(get_db_session)):
    """Get a task by ID"""
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put("/tasks/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db_session)
):
    """Update a task"""
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(task, field, value)

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db_session)):
    """Delete a task"""
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}


@app.patch("/tasks/{task_id}/complete")
def complete_task(task_id: int, db: Session = Depends(get_db_session)):
    """Mark task as completed"""
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.is_completed = True

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.patch("/tasks/{task_id}/uncomplete")
def uncomplete_task(task_id: int, db: Session = Depends(get_db_session)):
    """Mark task as incomplete"""
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.is_completed = False

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.get("/tasks/stats/summary")
def get_task_stats(db: Session = Depends(get_db_session)):
    """Get task statistics"""
    total_tasks = len(db.exec(select(Task)).all())
    completed_tasks = len(db.exec(select(Task).where(Task.is_completed)).all())
    pending_tasks = total_tasks - completed_tasks

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "completion_rate": round(
            (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 2
        ),
    }


@app.get("/scalar", include_in_schema=False)
async def scalar_html():
    """Scalar API documentation"""
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
    )
