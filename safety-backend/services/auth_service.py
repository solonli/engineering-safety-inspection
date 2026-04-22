from sqlalchemy.orm import Session
from models.user import User
from utils.security import hash_password, verify_password, create_access_token
from schemas.user import LoginRequest, RegisterRequest, TokenResponse


def authenticate_user(db: Session, username: str, password: str) -> User:
    """验证用户并返回用户对象"""
    user = db.query(User).filter(User.username == username, User.deleted == False).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def register_user(db: Session, req: RegisterRequest) -> User:
    """注册新用户"""
    existing = db.query(User).filter(User.username == req.username).first()
    if existing:
        raise ValueError("用户名已存在")
    user = User(
        username=req.username,
        hashed_password=hash_password(req.password),
        real_name=req.real_name,
        phone=req.phone,
        role=req.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_token_for_user(user: User) -> TokenResponse:
    """为用户生成Token"""
    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role,
    )
