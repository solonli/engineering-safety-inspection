from sqlalchemy import Column, String, Text, Integer, Integer, Float, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from models.base import Base, BaseModel


class DiagnosisReport(Base, BaseModel):
    """诊断报告主表"""
    __tablename__ = "diagnosis_reports"

    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, comment="关联项目")
    system_id = Column(Integer, ForeignKey("inspect_systems.id"), nullable=False, comment="关联巡查体系")
    title = Column(String(300), nullable=False, comment="报告标题")
    inspector_id = Column(Integer, ForeignKey("users.id"), comment="检查人")
    inspect_date = Column(String(20), comment="检查日期")
    total_score = Column(Float, default=0, comment="总分")
    score_rate = Column(Float, default=0, comment="得分率(%)")
    grade = Column(
        SAEnum("EXCELLENT", "GOOD", "QUALIFIED", "UNQUALIFIED", name="report_grade"),
        comment="等级：优秀/良好/合格/不合格",
    )
    status = Column(
        SAEnum("DRAFT", "SUBMITTED", "APPROVED", "REJECTED", name="report_status"),
        default="DRAFT",
        comment="报告状态",
    )
    summary = Column(Text, comment="检查总结")
    remark = Column(Text, comment="备注")

    # 关系
    project = relationship("Project")
    system = relationship("InspectSystem")
    inspector = relationship("User")
    check_results = relationship("ReportCheckResult", back_populates="report", cascade="all, delete-orphan")
    scores = relationship("ReportScore", back_populates="report", cascade="all, delete-orphan")


class ReportCheckResult(Base, BaseModel):
    """检查结果明细"""
    __tablename__ = "report_check_results"

    report_id = Column(Integer, ForeignKey("diagnosis_reports.id"), nullable=False, comment="关联报告")
    check_item_id = Column(Integer, ForeignKey("check_items.id"), nullable=False, comment="关联检查项")
    check_status = Column(
        SAEnum("NORMAL", "PROBLEM", "SKIPPED", name="check_status"),
        default="NORMAL",
        comment="检查状态：正常/有问题/甩项",
    )
    problem_template_id = Column(Integer, ForeignKey("problem_templates.id"), nullable=True, comment="关联问题模板")
    deduct_score = Column(Float, default=0, comment="扣分")
    actual_score = Column(Float, default=0, comment="实际得分")
    remark = Column(Text, comment="备注")

    # 关系
    report = relationship("DiagnosisReport", back_populates="check_results")
    check_item = relationship("CheckItem")
    problem_template = relationship("ProblemTemplate")


class ReportScore(Base, BaseModel):
    """评分表（双轨评分）"""
    __tablename__ = "report_scores"

    report_id = Column(Integer, ForeignKey("diagnosis_reports.id"), nullable=False, comment="关联报告")
    framework_type = Column(
        SAEnum("CONSTRUCTION", "SUPERVISION", name="report_framework_type"),
        nullable=False,
        comment="评价主体",
    )
    module_code = Column(String(50), nullable=False, comment="模块编码")
    module_name = Column(String(100), comment="模块名称")
    weight = Column(Float, default=0, comment="权重")
    raw_score = Column(Float, default=0, comment="原始得分率(%)")
    weighted_score = Column(Float, default=0, comment="加权得分")

    # 关系
    report = relationship("DiagnosisReport", back_populates="scores")
