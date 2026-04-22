from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ========== DiagnosisReport ==========
class ReportCreate(BaseModel):
    project_id: int
    system_id: int
    title: str
    inspector_id: Optional[int] = None
    inspect_date: Optional[str] = None
    framework_type: Optional[str] = "CONSTRUCTION"
    summary: Optional[str] = None


class ReportOut(BaseModel):
    id: int
    project_id: int
    system_id: int
    title: str
    inspector_id: Optional[int] = None
    inspect_date: Optional[str] = None
    total_score: float
    score_rate: float
    grade: Optional[str] = None
    status: str
    summary: Optional[str] = None
    remark: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class ReportDetailOut(ReportOut):
    check_results: List["CheckResultOut"] = []
    scores: List["ReportScoreOut"] = []


# ========== CheckResult ==========
class CheckResultInput(BaseModel):
    check_item_id: int
    check_status: str  # NORMAL/PROBLEM/SKIPPED
    problem_template_id: Optional[int] = None
    deduct_score: Optional[float] = 0
    remark: Optional[str] = None


class CheckResultBatchInput(BaseModel):
    results: List[CheckResultInput]


class CheckResultOut(BaseModel):
    id: int
    report_id: int
    check_item_id: int
    check_status: str
    problem_template_id: Optional[int] = None
    deduct_score: float
    actual_score: float
    remark: Optional[str] = None

    class Config:
        from_attributes = True


# ========== ReportScore ==========
class ReportScoreOut(BaseModel):
    id: int
    report_id: int
    framework_type: str
    module_code: str
    module_name: Optional[str] = None
    weight: float
    raw_score: float
    weighted_score: float

    class Config:
        from_attributes = True


class ScoreCalculateRequest(BaseModel):
    framework_type: str = "CONSTRUCTION"


class ModuleScoreOut(BaseModel):
    module_code: str
    module_name: str
    weight: float
    raw_score: float
    weighted_score: float


class ScoreCalculateResult(BaseModel):
    total_score: float
    score_rate: float
    grade: str
    module_scores: List[ModuleScoreOut] = []


# 解决前向引用
ReportDetailOut.model_rebuild()
