from sqlalchemy.orm import Session
from typing import List, Optional
from models.report import DiagnosisReport, ReportCheckResult, ReportScore
from models.inspect import CheckItem, ScoreWeightConfig
from models.hazard import Hazard
from schemas.report import (
    ReportCreate, CheckResultInput, CheckResultBatchInput,
    ScoreCalculateRequest, ScoreCalculateResult,
)
from datetime import datetime


def create_report(db: Session, data: ReportCreate) -> DiagnosisReport:
    """创建报告"""
    report = DiagnosisReport(
        project_id=data.project_id,
        system_id=data.system_id,
        title=data.title,
        inspector_id=data.inspector_id,
        inspect_date=data.inspect_date or datetime.now().strftime("%Y-%m-%d"),
        summary=data.summary,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def get_report_list(db: Session, page: int = 1, page_size: int = 20, project_id: int = None, status: str = None):
    """获取报告列表"""
    query = db.query(DiagnosisReport).filter(DiagnosisReport.deleted == False)
    if project_id:
        query = query.filter(DiagnosisReport.project_id == project_id)
    if status:
        query = query.filter(DiagnosisReport.status == status)
    total = query.count()
    items = query.order_by(DiagnosisReport.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_report_by_id(db: Session, report_id: int) -> Optional[DiagnosisReport]:
    return db.query(DiagnosisReport).filter(DiagnosisReport.id == report_id, DiagnosisReport.deleted == False).first()


def get_report_detail(db: Session, report_id: int) -> Optional[dict]:
    """获取报告详情（含检查结果和评分）"""
    report = get_report_by_id(db, report_id)
    if not report:
        return None

    check_results = db.query(ReportCheckResult).filter(
        ReportCheckResult.report_id == report_id,
        ReportCheckResult.deleted == False,
    ).all()

    scores = db.query(ReportScore).filter(
        ReportScore.report_id == report_id,
        ReportScore.deleted == False,
    ).all()

    return {
        "id": report.id,
        "project_id": report.project_id,
        "system_id": report.system_id,
        "title": report.title,
        "inspector_id": report.inspector_id,
        "inspect_date": report.inspect_date,
        "total_score": report.total_score,
        "score_rate": report.score_rate,
        "grade": report.grade,
        "status": report.status,
        "summary": report.summary,
        "remark": report.remark,
        "create_time": report.create_time.isoformat() if report.create_time else None,
        "check_results": [
            {
                "id": r.id,
                "report_id": r.report_id,
                "check_item_id": r.check_item_id,
                "check_status": r.check_status,
                "problem_template_id": r.problem_template_id,
                "deduct_score": r.deduct_score,
                "actual_score": r.actual_score,
                "remark": r.remark,
            }
            for r in check_results
        ],
        "scores": [
            {
                "id": s.id,
                "report_id": s.report_id,
                "framework_type": s.framework_type,
                "module_code": s.module_code,
                "module_name": s.module_name,
                "weight": s.weight,
                "raw_score": s.raw_score,
                "weighted_score": s.weighted_score,
            }
            for s in scores
        ],
    }


def save_check_results(db: Session, report_id: int, data: CheckResultBatchInput) -> List[ReportCheckResult]:
    """保存检查结果"""
    report = get_report_by_id(db, report_id)
    if not report:
        raise ValueError("报告不存在")

    results = []
    for item in data.results:
        # 查询检查项获取满分
        check_item = db.query(CheckItem).filter(CheckItem.id == item.check_item_id).first()
        max_score = check_item.max_score if check_item else 0

        # 计算实际得分
        if item.check_status == "NORMAL":
            actual_score = max_score
            deduct_score = 0
        elif item.check_status == "PROBLEM":
            deduct_score = item.deduct_score or 0
            actual_score = max(0, max_score - deduct_score)
        else:  # SKIPPED
            actual_score = 0
            deduct_score = 0

        # 查找是否已存在该检查项的结果
        existing = db.query(ReportCheckResult).filter(
            ReportCheckResult.report_id == report_id,
            ReportCheckResult.check_item_id == item.check_item_id,
            ReportCheckResult.deleted == False,
        ).first()

        if existing:
            existing.check_status = item.check_status
            existing.problem_template_id = item.problem_template_id
            existing.deduct_score = deduct_score
            existing.actual_score = actual_score
            existing.remark = item.remark
            results.append(existing)
        else:
            result = ReportCheckResult(
                report_id=report_id,
                check_item_id=item.check_item_id,
                check_status=item.check_status,
                problem_template_id=item.problem_template_id,
                deduct_score=deduct_score,
                actual_score=actual_score,
                remark=item.remark,
            )
            db.add(result)
            results.append(result)

    db.commit()
    for r in results:
        db.refresh(r)
    return results


def calculate_score(db: Session, report_id: int, framework_type: str = "CONSTRUCTION") -> ScoreCalculateResult:
    """
    双轨评分+甩项比例计算

    1. 获取报告下所有检查结果
    2. 分离正常/有问题/甩项
    3. 计算有效满分 = 总应得分 - 甩项应得分
    4. 计算实际得分 = 正常项满分 + 有问题项(应得分-扣分)
    5. 得分率 = 实际得分 / 有效满分 * 100
    6. 按模块汇总，乘以权重，得加权总分
    """
    report = get_report_by_id(db, report_id)
    if not report:
        raise ValueError("报告不存在")

    # 获取所有检查结果
    results = db.query(ReportCheckResult).filter(
        ReportCheckResult.report_id == report_id,
        ReportCheckResult.deleted == False,
    ).all()

    if not results:
        raise ValueError("没有检查结果数据")

    # 获取权重配置
    weights = db.query(ScoreWeightConfig).filter(
        ScoreWeightConfig.system_id == report.system_id,
        ScoreWeightConfig.framework_type == framework_type,
        ScoreWeightConfig.deleted == False,
    ).all()
    weight_map = {w.module_code: w for w in weights}

    # 按模块分组计算
    module_stats = {}  # module_code -> {total_max, normal_max, problem_max, problem_deduct, skipped_max}

    for r in results:
        check_item = db.query(CheckItem).filter(CheckItem.id == r.check_item_id).first()
        if not check_item:
            continue

        module_code = check_item.module_code or "default"
        max_score = check_item.max_score or 0

        if module_code not in module_stats:
            module_stats[module_code] = {
                "total_max": 0,
                "normal_max": 0,
                "problem_max": 0,
                "problem_deduct": 0,
                "skipped_max": 0,
                "module_name": "",
            }

        stats = module_stats[module_code]
        stats["total_max"] += max_score

        if r.check_status == "NORMAL":
            stats["normal_max"] += max_score
        elif r.check_status == "PROBLEM":
            stats["problem_max"] += max_score
            stats["problem_deduct"] += r.deduct_score
        else:  # SKIPPED
            stats["skipped_max"] += max_score

    # 计算各模块得分率
    module_scores = []
    total_weighted_score = 0
    total_weight = 0

    for module_code, stats in module_stats.items():
        effective_max = stats["total_max"] - stats["skipped_max"]
        if effective_max <= 0:
            raw_score = 100.0  # 全部甩项，按满分计
        else:
            actual_score = stats["normal_max"] + (stats["problem_max"] - stats["problem_deduct"])
            raw_score = (actual_score / effective_max) * 100

        # 获取权重
        weight_config = weight_map.get(module_code)
        weight = weight_config.weight if weight_config else 0
        module_name = weight_config.module_name if weight_config else module_code

        weighted_score = raw_score * weight / 100

        total_weighted_score += weighted_score
        total_weight += weight

        module_scores.append({
            "module_code": module_code,
            "module_name": module_name,
            "weight": weight,
            "raw_score": round(raw_score, 2),
            "weighted_score": round(weighted_score, 2),
        })

    # 总得分率（加权总分）
    if total_weight > 0:
        final_score_rate = total_weighted_score / total_weight * 100
    else:
        final_score_rate = 0

    final_score_rate = round(final_score_rate, 2)

    # 评定等级
    if final_score_rate >= 90:
        grade = "EXCELLENT"
    elif final_score_rate >= 75:
        grade = "GOOD"
    elif final_score_rate >= 60:
        grade = "QUALIFIED"
    else:
        grade = "UNQUALIFIED"

    # 更新报告
    report.total_score = round(total_weighted_score, 2)
    report.score_rate = final_score_rate
    report.grade = grade

    # 保存评分记录
    db.query(ReportScore).filter(ReportScore.report_id == report_id).delete()
    for ms in module_scores:
        score_record = ReportScore(
            report_id=report_id,
            framework_type=framework_type,
            module_code=ms["module_code"],
            module_name=ms["module_name"],
            weight=ms["weight"],
            raw_score=ms["raw_score"],
            weighted_score=ms["weighted_score"],
        )
        db.add(score_record)

    db.commit()
    db.refresh(report)

    return ScoreCalculateResult(
        total_score=round(total_weighted_score, 2),
        score_rate=final_score_rate,
        grade=grade,
        module_scores=[
            {
                "module_code": ms["module_code"],
                "module_name": ms["module_name"],
                "weight": ms["weight"],
                "raw_score": ms["raw_score"],
                "weighted_score": ms["weighted_score"],
            }
            for ms in module_scores
        ],
    )


def submit_report(db: Session, report_id: int) -> DiagnosisReport:
    """提交报告审核"""
    report = get_report_by_id(db, report_id)
    if not report:
        raise ValueError("报告不存在")
    report.status = "SUBMITTED"
    db.commit()
    db.refresh(report)
    return report


def approve_report(db: Session, report_id: int) -> DiagnosisReport:
    """审核通过"""
    report = get_report_by_id(db, report_id)
    if not report:
        raise ValueError("报告不存在")
    if report.status != "SUBMITTED":
        raise ValueError("报告状态不是待审核")
    report.status = "APPROVED"
    db.commit()
    db.refresh(report)
    return report


def reject_report(db: Session, report_id: int) -> DiagnosisReport:
    """审核驳回"""
    report = get_report_by_id(db, report_id)
    if not report:
        raise ValueError("报告不存在")
    if report.status != "SUBMITTED":
        raise ValueError("报告状态不是待审核")
    report.status = "REJECTED"
    db.commit()
    db.refresh(report)
    return report
