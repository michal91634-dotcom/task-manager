from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)


class ProjectOut(BaseModel):
    id: int
    name: str
    description: str


class UserCreate(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_]{3,50}$")
    password: str = Field(pattern=r"^[A-Za-z0-9!@#$%]{8,64}$")
    role: Literal["admin", "developer", "viewer"] = "viewer"


class UserOut(BaseModel):
    id: int
    username: str
    role: str

class UserUpdate(BaseModel):
    role: Literal["admin", "developer", "viewer"]

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str = Field(default="", max_length=1000)
    priority: Literal["low", "medium", "high"] = "medium"
    due_date: date | None = None
    project_id: int

class TaskOut(BaseModel):
    id: int
    title: str
    description: str
    status: str
    priority: str
    due_date: date | None
    created_at: datetime
    closed_at: datetime | None
    project_id: int
    assignee_id: int | None
class TaskUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str = Field(default="", max_length=1000)
    priority: Literal["low", "medium", "high"] = "medium"
    due_date: date | None = None

class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=1000)


class CommentOut(BaseModel):
    id: int
    content: str
    created_at: datetime
    task_id: int
    author_id: int | None

class ReportOut(BaseModel):
    total: int
    open_tasks: int
    by_status: dict[str, int]
    average_close_hours: float | None