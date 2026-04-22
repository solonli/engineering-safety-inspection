from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ========== InspectSystem ==========
class InspectSystemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    version: Optional[str] = "1.0"


class InspectSystemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    version: Optional[str] = None


class InspectSystemOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    status: str
    version: str
    creator_id: Optional[int] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== CheckCategory ==========
class CategoryCreate(BaseModel):
    name: str
    code: Optional[str] = None
    sort_order: Optional[int] = 0
    description: Optional[str] = None


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    sort_order: Optional[int] = None
    description: Optional[str] = None


class CategoryOut(BaseModel):
    id: int
    system_id: int
    name: str
    code: Optional[str] = None
    sort_order: int
    description: Optional[str] = None

    class Config:
        from_attributes = True


# ========== CheckItem ==========
class CheckItemCreate(BaseModel):
    name: str
    code: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: Optional[int] = 0
    max_score: Optional[float] = 0
    description: Optional[str] = None
    module_code: Optional[str] = None


class CheckItemUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    sort_order: Optional[int] = None
    max_score: Optional[float] = None
    description: Optional[str] = None
    module_code: Optional[str] = None


class CheckItemOut(BaseModel):
    id: int
    category_id: int
    parent_id: Optional[int] = None
    name: str
    code: Optional[str] = None
    sort_order: int
    max_score: float
    description: Optional[str] = None
    module_code: Optional[str] = None
    children: List["CheckItemOut"] = []
    templates: List["ProblemTemplateOut"] = []

    class Config:
        from_attributes = True


# ========== ProblemTemplate ==========
class ProblemTemplateCreate(BaseModel):
    title: str
    description: Optional[str] = None
    hazard_level: Optional[str] = "III"
    deduct_score: Optional[float] = 0
    rectify_suggestion: Optional[str] = None
    rectify_days: Optional[int] = 7
    regulation_clause: Optional[str] = None
    primary_responsible: Optional[str] = None
    secondary_responsible: Optional[str] = None
    sort_order: Optional[int] = 0


class ProblemTemplateUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    hazard_level: Optional[str] = None
    deduct_score: Optional[float] = None
    rectify_suggestion: Optional[str] = None
    rectify_days: Optional[int] = None
    regulation_clause: Optional[str] = None
    primary_responsible: Optional[str] = None
    secondary_responsible: Optional[str] = None
    sort_order: Optional[int] = None
    status: Optional[str] = None


class ProblemTemplateOut(BaseModel):
    id: int
    check_item_id: int
    title: str
    description: Optional[str] = None
    hazard_level: Optional[str] = None
    deduct_score: float
    rectify_suggestion: Optional[str] = None
    rectify_days: int
    regulation_clause: Optional[str] = None
    primary_responsible: Optional[str] = None
    secondary_responsible: Optional[str] = None
    sort_order: int
    status: str

    class Config:
        from_attributes = True


# ========== ScoreWeightConfig ==========
class WeightConfigItem(BaseModel):
    framework_type: str
    module_code: str
    module_name: str
    weight: float


class WeightConfigUpdate(BaseModel):
    weights: List[WeightConfigItem]


class WeightConfigOut(BaseModel):
    id: int
    system_id: int
    framework_type: str
    module_code: str
    module_name: str
    weight: float

    class Config:
        from_attributes = True


# ========== Tree ==========
class CategoryTreeOut(BaseModel):
    id: int
    name: str
    code: Optional[str] = None
    sort_order: int
    description: Optional[str] = None
    items: List[CheckItemOut] = []

    class Config:
        from_attributes = True


class InspectSystemTreeOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    status: str
    version: str
    categories: List[CategoryTreeOut] = []
    weights: List[WeightConfigOut] = []

    class Config:
        from_attributes = True


# 解决前向引用
CheckItemOut.model_rebuild()
