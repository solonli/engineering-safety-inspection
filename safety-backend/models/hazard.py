from sqlalchemy import Column, String, Text, Integer, Integer, Float, ForeignKey, Enum as SAEnum, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from models.base import Base, BaseModel


class Hazard(Base, BaseModel):
    """隐患表"""
    __tablename__ = "hazards"

    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, comment="关联项目")
    report_id = Column(Integer, ForeignKey("diagnosis_reports.id"), comment="关联报告")
    check_item_id = Column(Integer, ForeignKey("check_items.id"), comment="关联检查项")
    problem_template_id = Column(Integer, ForeignKey("problem_templates.id"), comment="关联问题模板")
    title = Column(String(300), nullable=False, comment="隐患标题")
    description = Column(Text, comment="隐患描述")
    hazard_level = Column(
        SAEnum("I", "II", "III", "IV", name="hazard_level_type"),
        comment="隐患等级",
    )
    status = Column(
        SAEnum("PENDING", "ASSIGNED", "RECTIFYING", "RECTIFIED", "REVIEWED", "CLOSED", name="hazard_status"),
        default="PENDING",
        comment="状态：待处理/已派发/整改中/已整改/已复查/已关闭",
    )
    rectify_deadline = Column(String(20), comment="整改期限")
    rectify_suggestion = Column(Text, comment="整改建议")
    responsible_person = Column(String(100), comment="整改责任人")
    reviewer_id = Column(Integer, ForeignKey("users.id"), comment="复查人")
    location = Column(String(300), comment="隐患位置")
    photos = Column(Text, comment="照片URL，逗号分隔")

    # 关系
    project = relationship("Project")
    report = relationship("DiagnosisReport")
    check_item = relationship("CheckItem")
    problem_template = relationship("ProblemTemplate")
    reviewer = relationship("User")
    records = relationship("HazardRecord", back_populates="hazard", cascade="all, delete-orphan")


class HazardRecord(Base, BaseModel):
    """隐患处理记录表"""
    __tablename__ = "hazard_records"

    hazard_id = Column(Integer, ForeignKey("hazards.id"), nullable=False, comment="关联隐患")
    operator_id = Column(Integer, ForeignKey("users.id"), comment="操作人")
    action = Column(
        SAEnum("ASSIGN", "RECTIFY", "REVIEW_PASS", "REVIEW_REJECT", "CLOSE", name="record_action"),
        nullable=False,
        comment="操作类型",
    )
    content = Column(Text, comment="操作内容")
    photos = Column(Text, comment="照片URL，逗号分隔")

    # 关系
    hazard = relationship("Hazard", back_populates="records")
    operator = relationship("User")
