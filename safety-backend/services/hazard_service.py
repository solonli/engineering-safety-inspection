from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta
from models.hazard import Hazard, HazardRecord
from models.user import User
from schemas.hazard import HazardCreate, HazardAssign, HazardRectify, HazardReview


def get_hazard_list(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    project_id: int = None,
    status: str = None,
    hazard_level: str = None,
):
    """获取隐患列表"""
    query = db.query(Hazard).filter(Hazard.deleted == False)
    if project_id:
        query = query.filter(Hazard.project_id == project_id)
    if status:
        query = query.filter(Hazard.status == status)
    if hazard_level:
        query = query.filter(Hazard.hazard_level == hazard_level)
    total = query.count()
    items = query.order_by(Hazard.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_hazard_by_id(db: Session, hazard_id: int) -> Optional[Hazard]:
    return db.query(Hazard).filter(Hazard.id == hazard_id, Hazard.deleted == False).first()


def get_hazard_detail(db: Session, hazard_id: int) -> Optional[dict]:
    """获取隐患详情（含处理记录）"""
    hazard = get_hazard_by_id(db, hazard_id)
    if not hazard:
        return None

    records = db.query(HazardRecord).filter(
        HazardRecord.hazard_id == hazard_id,
        HazardRecord.deleted == False,
    ).order_by(HazardRecord.create_time).all()

    return {
        "id": hazard.id,
        "project_id": hazard.project_id,
        "report_id": hazard.report_id,
        "check_item_id": hazard.check_item_id,
        "problem_template_id": hazard.problem_template_id,
        "title": hazard.title,
        "description": hazard.description,
        "hazard_level": hazard.hazard_level,
        "status": hazard.status,
        "rectify_deadline": hazard.rectify_deadline,
        "rectify_suggestion": hazard.rectify_suggestion,
        "responsible_person": hazard.responsible_person,
        "reviewer_id": hazard.reviewer_id,
        "location": hazard.location,
        "photos": hazard.photos,
        "create_time": hazard.create_time.isoformat() if hazard.create_time else None,
        "records": [
            {
                "id": r.id,
                "hazard_id": r.hazard_id,
                "operator_id": r.operator_id,
                "action": r.action,
                "content": r.content,
                "photos": r.photos,
                "create_time": r.create_time.isoformat() if r.create_time else None,
            }
            for r in records
        ],
    }


def create_hazard(db: Session, data: HazardCreate) -> Hazard:
    """创建隐患"""
    hazard = Hazard(
        project_id=data.project_id,
        report_id=data.report_id,
        check_item_id=data.check_item_id,
        problem_template_id=data.problem_template_id,
        title=data.title,
        description=data.description,
        hazard_level=data.hazard_level,
        rectify_suggestion=data.rectify_suggestion,
        responsible_person=data.responsible_person,
        location=data.location,
        photos=data.photos,
        status="PENDING",
    )
    db.add(hazard)
    db.commit()
    db.refresh(hazard)
    return hazard


def assign_hazard(db: Session, hazard: Hazard, data: HazardAssign, operator_id: int) -> Hazard:
    """派发整改"""
    hazard.status = "ASSIGNED"
    hazard.responsible_person = data.responsible_person
    hazard.rectify_deadline = data.rectify_deadline
    db.commit()

    # 记录操作
    record = HazardRecord(
        hazard_id=hazard.id,
        operator_id=operator_id,
        action="ASSIGN",
        content=f"派发给 {data.responsible_person}，整改期限 {data.rectify_deadline}" + (f"\n{data.remark}" if data.remark else ""),
    )
    db.add(record)
    db.commit()
    db.refresh(hazard)
    return hazard


def rectify_hazard(db: Session, hazard: Hazard, data: HazardRectify, operator_id: int) -> Hazard:
    """提交整改"""
    if hazard.status not in ("ASSIGNED", "RECTIFYING"):
        raise ValueError("当前状态不允许提交整改")
    hazard.status = "RECTIFIED"
    db.commit()

    record = HazardRecord(
        hazard_id=hazard.id,
        operator_id=operator_id,
        action="RECTIFY",
        content=data.content,
        photos=data.photos,
    )
    db.add(record)
    db.commit()
    db.refresh(hazard)
    return hazard


def review_hazard(db: Session, hazard: Hazard, data: HazardReview, operator_id: int, reviewer_id: int) -> Hazard:
    """复查验收"""
    if hazard.status != "RECTIFIED":
        raise ValueError("当前状态不允许复查")

    if data.passed:
        hazard.status = "CLOSED"
        action = "REVIEW_PASS"
        content = f"复查通过：{data.content}"
    else:
        hazard.status = "RECTIFYING"
        action = "REVIEW_REJECT"
        content = f"复查不通过：{data.content}，请重新整改"

    hazard.reviewer_id = reviewer_id
    db.commit()

    record = HazardRecord(
        hazard_id=hazard.id,
        operator_id=operator_id,
        action=action,
        content=content,
        photos=data.photos,
    )
    db.add(record)
    db.commit()
    db.refresh(hazard)
    return hazard
