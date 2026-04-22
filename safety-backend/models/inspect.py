from sqlalchemy import Column, String, Text, Integer, Integer, Float, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from models.base import Base, BaseModel


class InspectSystem(Base, BaseModel):
    """巡查体系表"""
    __tablename__ = "inspect_systems"

    name = Column(String(200), nullable=False, comment="体系名称")
    description = Column(Text, comment="体系描述")
    status = Column(
        SAEnum("DRAFT", "PUBLISHED", "ARCHIVED", name="system_status"),
        default="DRAFT",
        comment="状态",
    )
    version = Column(String(20), default="1.0", comment="版本号")
    creator_id = Column(Integer, ForeignKey("users.id"), comment="创建人")

    # 关系
    categories = relationship("CheckCategory", back_populates="system", cascade="all, delete-orphan")
    weights = relationship("ScoreWeightConfig", back_populates="system", cascade="all, delete-orphan")
    creator = relationship("User")


class CheckCategory(Base, BaseModel):
    """检查分类表（一级分类）"""
    __tablename__ = "check_categories"

    system_id = Column(Integer, ForeignKey("inspect_systems.id"), nullable=False, comment="所属体系")
    name = Column(String(200), nullable=False, comment="分类名称")
    code = Column(String(50), comment="分类编码")
    sort_order = Column(Integer, default=0, comment="排序")
    description = Column(Text, comment="分类描述")

    # 关系
    system = relationship("InspectSystem", back_populates="categories")
    items = relationship("CheckItem", back_populates="category", cascade="all, delete-orphan")


class CheckItem(Base, BaseModel):
    """检查项表（二级子项+三级检查点，parent_id自关联树）"""
    __tablename__ = "check_items"

    category_id = Column(Integer, ForeignKey("check_categories.id"), nullable=False, comment="所属分类")
    parent_id = Column(Integer, ForeignKey("check_items.id"), nullable=True, comment="父检查项ID（自关联）")
    name = Column(String(300), nullable=False, comment="检查项名称")
    code = Column(String(50), comment="检查项编码")
    sort_order = Column(Integer, default=0, comment="排序")
    max_score = Column(Float, default=0, comment="满分分值")
    description = Column(Text, comment="检查要点描述")
    module_code = Column(String(50), comment="所属评分模块编码")

    # 关系
    category = relationship("CheckCategory", back_populates="items")
    parent = relationship("CheckItem", remote_side="CheckItem.id", foreign_keys=[parent_id])
    children = relationship("CheckItem", back_populates="parent", foreign_keys=[parent_id], cascade="all, delete-orphan")
    templates = relationship("ProblemTemplate", back_populates="check_item", cascade="all, delete-orphan")


class ProblemTemplate(Base, BaseModel):
    """问题模板表"""
    __tablename__ = "problem_templates"

    check_item_id = Column(Integer, ForeignKey("check_items.id"), nullable=False, comment="关联检查项")
    title = Column(String(300), nullable=False, comment="问题标题")
    description = Column(Text, comment="问题描述")
    hazard_level = Column(
        SAEnum("I", "II", "III", "IV", name="hazard_level"),
        comment="隐患等级：I-重大 II-较大 III-一般 IV-轻微",
    )
    deduct_score = Column(Float, default=0, comment="扣分分值")
    rectify_suggestion = Column(Text, comment="整改建议")
    rectify_days = Column(Integer, default=7, comment="整改期限（天）")
    regulation_clause = Column(String(500), comment="依据条款")
    primary_responsible = Column(String(100), comment="主要责任人")
    secondary_responsible = Column(String(100), comment="次要责任人")
    sort_order = Column(Integer, default=0, comment="排序")
    status = Column(
        SAEnum("ENABLED", "DISABLED", name="template_status"),
        default="ENABLED",
        comment="状态",
    )

    # 关系
    check_item = relationship("CheckItem", back_populates="templates")


class ScoreWeightConfig(Base, BaseModel):
    """权重配置表"""
    __tablename__ = "score_weight_configs"

    system_id = Column(Integer, ForeignKey("inspect_systems.id"), nullable=False, comment="所属体系")
    framework_type = Column(
        SAEnum("CONSTRUCTION", "SUPERVISION", name="framework_type"),
        nullable=False,
        comment="评价主体：施工/监理",
    )
    module_code = Column(String(50), nullable=False, comment="模块编码")
    module_name = Column(String(100), nullable=False, comment="模块名称")
    weight = Column(Float, nullable=False, comment="权重值")

    # 关系
    system = relationship("InspectSystem", back_populates="weights")
