from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.report import (
    ReportCreate, ReportOut, CheckResultBatchInput,
    ScoreCalculateRequest,
)
from schemas.common import ApiResponse, PaginatedResponse
from models.user import User
from utils.deps import get_current_user
from services import report_service

router = APIRouter(prefix="/api/v1/reports", tags=["报告管理"])


@router.post("", summary="创建报告")
def create_report(
    req: ReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = report_service.create_report(db, req)
    return ApiResponse.success(data=ReportOut.model_validate(report).model_dump(), message="创建成功")


@router.post("/{report_id}/check-results", summary="保存检查结果")
def save_check_results(
    report_id: int,
    req: CheckResultBatchInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        results = report_service.save_check_results(db, report_id, req)
        return ApiResponse.success(
            data=[{"id": r.id, "check_item_id": r.check_item_id, "check_status": r.check_status, "actual_score": r.actual_score} for r in results],
            message=f"保存成功，共{len(results)}条记录",
        )
    except ValueError as e:
        return ApiResponse.error(code=404, message=str(e))


@router.post("/{report_id}/calculate-score", summary="触发评分计算")
def calculate_score(
    report_id: int,
    req: ScoreCalculateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = report_service.calculate_score(db, report_id, req.framework_type)
        return ApiResponse.success(data=result.model_dump(), message="评分计算完成")
    except ValueError as e:
        return ApiResponse.error(code=400, message=str(e))


@router.get("", summary="报告列表")
def list_reports(
    page: int = 1,
    page_size: int = 20,
    project_id: int = None,
    status: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = report_service.get_report_list(db, page, page_size, project_id, status)
    return PaginatedResponse.success(
        items=[ReportOut.model_validate(r).model_dump() for r in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{report_id}", summary="报告详情")
def get_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    detail = report_service.get_report_detail(db, report_id)
    if not detail:
        return ApiResponse.error(code=404, message="报告不存在")
    return ApiResponse.success(data=detail)


@router.post("/{report_id}/submit", summary="提交审核")
def submit_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        report = report_service.submit_report(db, report_id)
        return ApiResponse.success(data=ReportOut.model_validate(report).model_dump(), message="提交成功")
    except ValueError as e:
        return ApiResponse.error(code=400, message=str(e))


@router.post("/{report_id}/approve", summary="审核通过")
def approve_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        report = report_service.approve_report(db, report_id)
        return ApiResponse.success(data=ReportOut.model_validate(report).model_dump(), message="审核通过")
    except ValueError as e:
        return ApiResponse.error(code=400, message=str(e))


@router.post("/{report_id}/reject", summary="审核驳回")
def reject_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        report = report_service.reject_report(db, report_id)
        return ApiResponse.success(data=ReportOut.model_validate(report).model_dump(), message="已驳回")
    except ValueError as e:
        return ApiResponse.error(code=400, message=str(e))
