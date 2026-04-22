from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.project import ProjectCreate, ProjectUpdate, ProjectOut
from schemas.common import ApiResponse, PaginatedResponse
from models.project import Project
from models.user import User
from utils.deps import get_current_user

router = APIRouter(prefix="/api/v1/projects", tags=["项目管理"])


@router.get("", summary="项目列表")
def list_projects(
    page: int = 1,
    page_size: int = 20,
    status: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Project).filter(Project.deleted == False)
    if status:
        query = query.filter(Project.status == status)
    total = query.count()
    items = query.order_by(Project.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return PaginatedResponse.success(
        items=[ProjectOut.model_validate(p).model_dump() for p in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{project_id}", summary="项目详情")
def get_project(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id, Project.deleted == False).first()
    if not project:
        return ApiResponse.error(code=404, message="项目不存在")
    return ApiResponse.success(data=ProjectOut.model_validate(project).model_dump())


@router.post("", summary="创建项目")
def create_project(
    req: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = Project(**req.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return ApiResponse.success(data=ProjectOut.model_validate(project).model_dump(), message="创建成功")


@router.put("/{project_id}", summary="更新项目")
def update_project(
    project_id: int,
    req: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.deleted == False).first()
    if not project:
        return ApiResponse.error(code=404, message="项目不存在")
    for field, value in req.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return ApiResponse.success(data=ProjectOut.model_validate(project).model_dump(), message="更新成功")


@router.delete("/{project_id}", summary="删除项目")
def delete_project(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id, Project.deleted == False).first()
    if not project:
        return ApiResponse.error(code=404, message="项目不存在")
    project.deleted = True
    db.commit()
    return ApiResponse.success(message="删除成功")
