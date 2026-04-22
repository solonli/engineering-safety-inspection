from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.hazard import HazardCreate, HazardAssign, HazardRectify, HazardReview
from schemas.common import ApiResponse, PaginatedResponse
from models.user import User
from utils.deps import get_current_user
from services import hazard_service

router = APIRouter(prefix="/api/v1/hazards", tags=["隐患管理"])


@router.get("", summary="隐患列表")
def list_hazards(
    page: int = 1,
    page_size: int = 20,
    project_id: int = None,
    status: str = None,
    hazard_level: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = hazard_service.get_hazard_list(db, page, page_size, project_id, status, hazard_level)
    return PaginatedResponse.success(
        items=[{
            "id": h.id,
            "project_id": h.project_id,
            "title": h.title,
            "hazard_level": h.hazard_level,
            "status": h.status,
            "responsible_person": h.responsible_person,
            "rectify_deadline": h.rectify_deadline,
            "create_time": h.create_time.isoformat() if h.create_time else None,
        } for h in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{hazard_id}", summary="隐患详情")
def get_hazard(hazard_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    detail = hazard_service.get_hazard_detail(db, hazard_id)
    if not detail:
        return ApiResponse.error(code=404, message="隐患不存在")
    return ApiResponse.success(data=detail)


@router.post("", summary="创建隐患")
def create_hazard(
    req: HazardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hazard = hazard_service.create_hazard(db, req)
    return ApiResponse.success(data={"id": hazard.id, "title": hazard.title}, message="创建成功")


@router.post("/{hazard_id}/assign", summary="派发整改")
def assign_hazard(
    hazard_id: int,
    req: HazardAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hazard = hazard_service.get_hazard_by_id(db, hazard_id)
    if not hazard:
        return ApiResponse.error(code=404, message="隐患不存在")
    try:
        hazard = hazard_service.assign_hazard(db, hazard, req, current_user.id)
        return ApiResponse.success(data={"id": hazard.id, "status": hazard.status}, message="派发成功")
    except ValueError as e:
        return ApiResponse.error(code=400, message=str(e))


@router.post("/{hazard_id}/rectify", summary="提交整改")
def rectify_hazard(
    hazard_id: int,
    req: HazardRectify,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hazard = hazard_service.get_hazard_by_id(db, hazard_id)
    if not hazard:
        return ApiResponse.error(code=404, message="隐患不存在")
    try:
        hazard = hazard_service.rectify_hazard(db, hazard, req, current_user.id)
        return ApiResponse.success(data={"id": hazard.id, "status": hazard.status}, message="整改提交成功")
    except ValueError as e:
        return ApiResponse.error(code=400, message=str(e))


@router.post("/{hazard_id}/review", summary="复查验收")
def review_hazard(
    hazard_id: int,
    req: HazardReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hazard = hazard_service.get_hazard_by_id(db, hazard_id)
    if not hazard:
        return ApiResponse.error(code=404, message="隐患不存在")
    try:
        hazard = hazard_service.review_hazard(db, hazard, req, current_user.id, current_user.id)
        return ApiResponse.success(data={"id": hazard.id, "status": hazard.status}, message="复查完成")
    except ValueError as e:
        return ApiResponse.error(code=400, message=str(e))
