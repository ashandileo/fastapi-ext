import os
from datetime import datetime
from typing import Optional

from dotenv import load_dotenv
from sqlmodel import Field, Session, SQLModel, create_engine

load_dotenv(override=True)

engine = create_engine(os.getenv("DATABASE_URL"))


def get_db_session():
    with Session(engine) as session:
        yield session


class Task(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    deadline: Optional[datetime] = Field(default=None)
    is_completed: bool = Field(default=False)


class TaskCreate(SQLModel):
    name: str
    deadline: Optional[datetime] = None


class TaskUpdate(SQLModel):
    name: Optional[str] = None
    deadline: Optional[datetime] = None
    is_completed: Optional[bool] = None


class TaskRead(SQLModel):
    id: int
    name: str
    deadline: Optional[datetime]
    is_completed: bool
