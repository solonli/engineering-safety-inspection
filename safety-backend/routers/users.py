from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas.user import UserCreate, UserUpdate, UserOut
from schemas.common import ApiResponse, PaginatedResponse
from models.user import User
from utils.deps import get_current_user, require_role
from utils.security import hash_password

router = APIRouter(prefix="/api/v1/users", tags=["用户管理"])


@router.get("/me", summary="获取当前用户信息")
def get_me(current_user: User = Depends(get_current_user)):
    return ApiResponse.success(data=UserOut.model_validate(current_user).model_dump())


@router.get("", summary="用户列表")
def list_users(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN")),
):
    query = db.query(User).filter(User.deleted == False)
    total = query.count()
    items = query.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return PaginatedResponse.success(
        items=[UserOut.model_validate(u).model_dump() for u in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", summary="创建用户")
def create_user(
    req: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN")),
):
    existing = db.query(User).filter(User.username == req.username).first()
    if existing:
        return ApiResponse.error(code=400, message="用户名已存在")
    user = User(
        username=req.username,
        hashed_password=hash_password(req.password),
        real_name=req.real_name,
        phone=req.phone,
        email=req.email,
        role=req.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return ApiResponse.success(data=UserOut.model_validate(user).model_dump(), message="创建成功")


@router.put("/{user_id}", summary="更新用户")
def update_user(
    user_id: int,
    req: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN")),
):
    user = db.query(User).filter(User.id == user_id, User.deleted == False).first()
    if not user:
        return ApiResponse.error(code=404, message="用户不存在")
    for field, value in req.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return ApiResponse.success(data=UserOut.model_validate(user).model_dump(), message="更新成功")
