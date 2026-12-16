from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from datetime import datetime

class TaskCreate(BaseModel):

    title:str = Field(min_length=1, max_length=150)
    description: str | None = None
    status: Literal["todo", "in_progress", "done"] = "todo"
    priority: Literal["low", "medium", "high"] = "medium"
    deadline: datetime | None = None

class TaskUpdate(BaseModel):

    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    status: Literal["todo", "in_progress", "done"] | None = None
    priority: Literal["low", "medium", "high"] | None = None
    deadline: datetime | None = None

class TaskResponse(BaseModel):

    id: int
    project_id: int
    assignee_id: int | None
    title: str
    description: str | None
    status: Literal["todo", "in_progress", "done"]
    priority: Literal["low", "medium", "high"]
    created_at: datetime
    deadline: datetime | None


    model_config = ConfigDict(from_attributes=True)
