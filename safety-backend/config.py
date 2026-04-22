import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据库配置 - SQLite开发数据库
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'safety.db')}")

# JWT配置
SECRET_KEY = os.getenv("SECRET_KEY", "safety-inspect-secret-key-2024-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24小时

# 项目信息
PROJECT_NAME = "安全管理巡查诊治系统"
PROJECT_VERSION = "1.0.0"
API_PREFIX = "/api/v1"
