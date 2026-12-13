from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.project import ProjectCreate, ProjectResponse
from connection import get_db
from models.user import User
from models.project import Project
from dependencies.auth import get_current_user
from models.project_members import ProjectMember

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.post("/", response_model=ProjectResponse, status_code=201)
async def create_project(project: ProjectCreate, db: AsyncSession = Depends(get_db), current_user: User= Depends(get_current_user)):

    new_project = Project(name=project.name, description=project.description)

    db.add(new_project)
    await db.flush()

    project_member = ProjectMember(user_id=current_user.id, project_id=new_project.id, role="owner")

    db.add(project_member)

    await db.commit()
    await db.refresh(new_project)

    return new_project
