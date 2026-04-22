from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectCreate(BaseModel):
    name: str
    code: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    manager_id: Optional[int] = None
    supervisor_id: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    manager_id: Optional[int] = None
    supervisor_id: Optional[int] = None
    status: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class ProjectOut(BaseModel):
    id: int
    name: str
    code: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    manager_id: Optional[int] = None
    supervisor_id: Optional[int] = None
    status: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True
