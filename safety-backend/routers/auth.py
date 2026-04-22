from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas.user import LoginRequest, RegisterRequest, TokenResponse, UserOut
from schemas.common import ApiResponse
from services.auth_service import authenticate_user, register_user, create_token_for_user

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])


@router.post("/login", summary="用户登录")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, req.username, req.password)
    if not user:
        return ApiResponse.error(code=401, message="用户名或密码错误")
    if not user.is_active:
        return ApiResponse.error(code=403, message="用户已被禁用")
    token_data = create_token_for_user(user)
    return ApiResponse.success(data=token_data.model_dump())


@router.post("/register", summary="用户注册")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    try:
        user = register_user(db, req)
        return ApiResponse.success(data=UserOut.model_validate(user).model_dump(), message="注册成功")
    except ValueError as e:
        return ApiResponse.error(code=400, message=str(e))
