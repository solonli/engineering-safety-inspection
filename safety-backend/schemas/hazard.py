from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class HazardCreate(BaseModel):
    project_id: int
    report_id: Optional[int] = None
    check_item_id: Optional[int] = None
    problem_template_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    hazard_level: Optional[str] = "III"
    rectify_suggestion: Optional[str] = None
    responsible_person: Optional[str] = None
    location: Optional[str] = None
    photos: Optional[str] = None


class HazardAssign(BaseModel):
    responsible_person: str
    rectify_deadline: str
    remark: Optional[str] = None


class HazardRectify(BaseModel):
    content: str
    photos: Optional[str] = None


class HazardReview(BaseModel):
    passed: bool
    content: str
    photos: Optional[str] = None


class HazardOut(BaseModel):
    id: int
    project_id: int
    report_id: Optional[int] = None
    check_item_id: Optional[int] = None
    problem_template_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    hazard_level: Optional[str] = None
    status: str
    rectify_deadline: Optional[str] = None
    rectify_suggestion: Optional[str] = None
    responsible_person: Optional[str] = None
    reviewer_id: Optional[int] = None
    location: Optional[str] = None
    photos: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class HazardDetailOut(HazardOut):
    records: List["HazardRecordOut"] = []


class HazardRecordOut(BaseModel):
    id: int
    hazard_id: int
    operator_id: Optional[int] = None
    action: str
    content: Optional[str] = None
    photos: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


# 解决前向引用
HazardDetailOut.model_rebuild()
