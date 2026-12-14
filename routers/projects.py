from fastapi import APIRouter, Depends, HTTPException, Response, Query
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from connection import get_db
from models.user import User
from models.project import Project
from dependencies.auth import get_current_user
from models.project_members import ProjectMember
from sqlalchemy import select, update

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

@router.get("/", response_model=list[ProjectResponse], status_code= 200)
async def get_projects(db: AsyncSession= Depends(get_db), current_user: User = Depends(get_current_user), limit: int = Query(default=10, ge=1, le=100), offset: int = Query(default=0, ge=0)):

    projects = await db.execute(select(Project)
                                .join(ProjectMember, Project.id == ProjectMember.project_id)
                                .where(ProjectMember.user_id == current_user.id)
                                .order_by(Project.id)
                                .limit(limit)
                                .offset(offset))

    return projects.scalars().all()



@router.get("/{project_id}", response_model=ProjectResponse, status_code=200)
async def get_project(project_id: int, db = Depends(get_db), current_user: User = Depends(get_current_user)):

    project = (await db.execute(select(Project).join(ProjectMember, ProjectMember.project_id == Project.id).where(Project.id == project_id, ProjectMember.user_id == current_user.id))).scalar_one_or_none()

    if project is None:
        raise HTTPException(status_code=404, detail="Not found")

    return project



@router.patch("/{project_id}", response_model= ProjectResponse, status_code=200)
async def patch_project(project_id: int, upd_data: ProjectUpdate, db=Depends(get_db), current_user=Depends(get_current_user)):

    project_update = upd_data.model_dump(exclude_unset=True)
    project = (await db.execute(select(Project)
                                .join(ProjectMember, ProjectMember.project_id == Project.id)
                                .where(Project.id == project_id, ProjectMember.user_id == current_user.id, ProjectMember.role == "owner"))).scalar_one_or_none()

    if project is None:
        raise HTTPException(status_code=404, detail="Not found")

    if "name" in project_update and project_update["name"] is None:
        raise HTTPException(status_code=422, detail="Name cannot be null")

    for key, value in project_update.items():
        setattr(project, key, value)

    await db.commit()
    await db.refresh(project)

    return project

@router.delete("/{project_id}", status_code=204)
async def delete_project(project_id: int, db = Depends(get_db), current_user = Depends(get_current_user)):

    project = (await db.execute(select(Project)
                                .join(ProjectMember, ProjectMember.project_id == Project.id)
                                .where(ProjectMember.user_id == current_user.id, ProjectMember.role == "owner",Project.id == project_id))).scalar_one_or_none()

    if project is None:
        raise HTTPException(status_code=404, detail="Not found")

    await db.delete(project)
    await db.commit()

    return Response(status_code=204)
