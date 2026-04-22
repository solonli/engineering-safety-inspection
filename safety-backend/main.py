from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import PROJECT_NAME, PROJECT_VERSION
from database import init_db
from routers import auth, users, projects, inspect, reports, hazards

app = FastAPI(
    title=PROJECT_NAME,
    version=PROJECT_VERSION,
    description="安全管理巡查诊治系统后端API",
)

# 跨域配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    """启动时初始化数据库"""
    init_db()


@app.get("/", tags=["健康检查"])
def health_check():
    return {"status": "ok", "service": PROJECT_NAME, "version": PROJECT_VERSION}


# 注册路由
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(inspect.router)
app.include_router(reports.router)
app.include_router(hazards.router)
