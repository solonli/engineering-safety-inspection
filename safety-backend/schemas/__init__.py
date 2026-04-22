# schemas
from schemas.common import ApiResponse, PaginatedResponse, PaginationParams
from schemas.user import LoginRequest, RegisterRequest, TokenResponse, UserCreate, UserUpdate, UserOut
from schemas.project import ProjectCreate, ProjectUpdate, ProjectOut
from schemas.inspect import (
    InspectSystemCreate, InspectSystemUpdate, InspectSystemOut,
    CategoryCreate, CategoryUpdate, CategoryOut,
    CheckItemCreate, CheckItemUpdate, CheckItemOut,
    ProblemTemplateCreate, ProblemTemplateUpdate, ProblemTemplateOut,
    WeightConfigItem, WeightConfigUpdate, WeightConfigOut,
    CategoryTreeOut, InspectSystemTreeOut,
)
from schemas.report import (
    ReportCreate, ReportOut, ReportDetailOut,
    CheckResultInput, CheckResultBatchInput, CheckResultOut,
    ReportScoreOut, ScoreCalculateRequest, ScoreCalculateResult,
)
from schemas.hazard import (
    HazardCreate, HazardAssign, HazardRectify, HazardReview,
    HazardOut, HazardDetailOut, HazardRecordOut,
)
