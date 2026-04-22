from sqlalchemy import Column, String, Boolean, Enum as SAEnum
from models.base import Base, BaseModel


class User(Base, BaseModel):
    __tablename__ = "users"

    username = Column(String(50), unique=True, nullable=False, comment="用户名")
    hashed_password = Column(String(255), nullable=False, comment="密码哈希")
    real_name = Column(String(50), comment="真实姓名")
    phone = Column(String(20), comment="手机号")
    email = Column(String(100), comment="邮箱")
    role = Column(
        SAEnum("ADMIN", "INSPECTOR", "PROJECT_MANAGER", "SUPERVISOR", name="user_role"),
        default="INSPECTOR",
        comment="角色",
    )
    avatar = Column(String(500), comment="头像URL")
    is_active = Column(Boolean, default=True, comment="是否启用")
