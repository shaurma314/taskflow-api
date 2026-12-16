from fastapi import Depends, HTTPException, APIRouter, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.task import TaskCreate, TaskResponse, TaskUpdate
from connection import get_db
from dependencies.auth import get_current_user
from models.user import User
from models.task import Task
from models.project import Project
from models.project_members import ProjectMember

router = APIRouter(prefix="/projects/{project_id}/tasks", tags=["Tasks"])

@router.post("/", response_model= TaskResponse, status_code=201)
async def create_task(project_id: int, new_task: TaskCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):

    project = (await db.execute(select(Project)
                                .join(ProjectMember, ProjectMember.project_id == Project.id)
                                .where(ProjectMember.user_id == current_user.id, Project.id == project_id))).scalar_one_or_none()


    if project is None:
            raise HTTPException(status_code=404, detail="Project not found")

    task = Task(title=new_task.title,
                description=new_task.description,
                status=new_task.status,
                priority=new_task.priority,
                project_id = project.id,
                deadline=new_task.deadline)

    db.add(task)

    await db.commit()
    await db.refresh(task)

    return task

@router.get("/", response_model=list[TaskResponse], status_code=200)
async def get_tasks(project_id: int, limit: int = Query(default=10, ge=1, le=100), offset: int = Query(default=0, ge=0), db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):

      project = (await db.execute(select(Project)
                                  .join(ProjectMember, ProjectMember.project_id == Project.id)
                                  .where(ProjectMember.user_id == current_user.id, Project.id == project_id))).scalar_one_or_none()

      if project is None:
            raise HTTPException(status_code=404, detail="Project not found")

      tasks = (await db.execute(select(Task)
                                .where(Task.project_id == project_id)
                                .order_by(Task.id).limit(limit).offset(offset))).scalars().all()

      return tasks


@router.get("/{task_id}", status_code=200, response_model=TaskResponse)
async def get_task(task_id: int, project_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):

      project = (await db.execute(select(Project)
                                  .join(ProjectMember, ProjectMember.project_id == Project.id)
                                  .where(ProjectMember.user_id == current_user.id, Project.id == project_id))).scalar_one_or_none()

      if project is None:
            raise HTTPException(status_code=404, detail="Project not found")

      task = (await db.execute(select(Task)
                               .where(Task.id == task_id, Task.project_id == project.id))).scalar_one_or_none()

      if task is None:
            raise HTTPException(status_code=404, detail="Task not found")

      return task
