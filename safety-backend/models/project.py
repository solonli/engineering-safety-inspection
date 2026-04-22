from sqlalchemy import Column, String, Text, Integer, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from models.base import Base, BaseModel


class Project(Base, BaseModel):
    __tablename__ = "projects"

    name = Column(String(200), nullable=False, comment="项目名称")
    code = Column(String(50), unique=True, comment="项目编号")
    address = Column(String(500), comment="项目地址")
    description = Column(Text, comment="项目描述")
    manager_id = Column(Integer, ForeignKey("users.id"), comment="项目经理ID")
    supervisor_id = Column(Integer, ForeignKey("users.id"), comment="监理负责人ID")
    status = Column(
        SAEnum("PREPARING", "IN_PROGRESS", "COMPLETED", "SUSPENDED", name="project_status"),
        default="PREPARING",
        comment="项目状态",
    )
    start_date = Column(String(20), comment="开工日期")
    end_date = Column(String(20), comment="竣工日期")

    # 关系
    manager = relationship("User", foreign_keys=[manager_id])
    supervisor = relationship("User", foreign_keys=[supervisor_id])
