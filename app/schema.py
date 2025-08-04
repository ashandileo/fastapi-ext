from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class Task(BaseModel):
    id: int
    name: str
    deadline: Optional[datetime]
    is_completed: bool


class TaskCreate(BaseModel):
    name: str
    deadline: Optional[datetime] = None


class TaskUpdate(BaseModel):
    name: Optional[str] = None
    deadline: Optional[datetime] = None
    is_completed: Optional[bool] = None


class TaskRead(BaseModel):
    id: int
    name: str
    deadline: Optional[datetime]
    is_completed: bool
