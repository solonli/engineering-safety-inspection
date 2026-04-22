from sqlalchemy.orm import Session
from typing import List, Optional
from models.inspect import InspectSystem, CheckCategory, CheckItem, ProblemTemplate, ScoreWeightConfig
from schemas.inspect import (
    InspectSystemCreate, InspectSystemUpdate,
    CategoryCreate, CategoryUpdate,
    CheckItemCreate, CheckItemUpdate,
    ProblemTemplateCreate, ProblemTemplateUpdate,
    WeightConfigItem, WeightConfigUpdate,
    InspectSystemTreeOut, CategoryTreeOut, CheckItemOut, ProblemTemplateOut, WeightConfigOut,
)


# ========== InspectSystem ==========
def get_system_list(db: Session, page: int = 1, page_size: int = 20, keyword: str = None):
    """获取体系列表"""
    query = db.query(InspectSystem).filter(InspectSystem.deleted == False)
    if keyword:
        query = query.filter(InspectSystem.name.contains(keyword))
    total = query.count()
    items = query.order_by(InspectSystem.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_system_by_id(db: Session, system_id: int) -> Optional[InspectSystem]:
    return db.query(InspectSystem).filter(InspectSystem.id == system_id, InspectSystem.deleted == False).first()


def create_system(db: Session, data: InspectSystemCreate, creator_id: int) -> InspectSystem:
    system = InspectSystem(
        name=data.name,
        description=data.description,
        version=data.version,
        creator_id=creator_id,
    )
    db.add(system)
    db.commit()
    db.refresh(system)
    return system


def update_system(db: Session, system: InspectSystem, data: InspectSystemUpdate) -> InspectSystem:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(system, field, value)
    db.commit()
    db.refresh(system)
    return system


def delete_system(db: Session, system: InspectSystem):
    system.deleted = True
    db.commit()


def copy_system(db: Session, system: InspectSystem, creator_id: int) -> InspectSystem:
    """复制体系（含分类、检查项、问题模板、权重配置）"""
    new_system = InspectSystem(
        name=f"{system.name}（副本）",
        description=system.description,
        version=system.version,
        creator_id=creator_id,
    )
    db.add(new_system)
    db.flush()

    # 复制权重配置
    for w in system.weights:
        new_w = ScoreWeightConfig(
            system_id=new_system.id,
            framework_type=w.framework_type,
            module_code=w.module_code,
            module_name=w.module_name,
            weight=w.weight,
        )
        db.add(new_w)

    # 复制分类、检查项、问题模板
    for cat in system.categories:
        new_cat = CheckCategory(
            system_id=new_system.id,
            name=cat.name,
            code=cat.code,
            sort_order=cat.sort_order,
            description=cat.description,
        )
        db.add(new_cat)
        db.flush()
        _copy_items_recursive(db, cat.items, new_cat.id, parent_id=None)

    db.commit()
    db.refresh(new_system)
    return new_system


def _copy_items_recursive(db: Session, items: List[CheckItem], category_id: int, parent_id: Optional[int]):
    """递归复制检查项"""
    for item in items:
        new_item = CheckItem(
            category_id=category_id,
            parent_id=parent_id,
            name=item.name,
            code=item.code,
            sort_order=item.sort_order,
            max_score=item.max_score,
            description=item.description,
            module_code=item.module_code,
        )
        db.add(new_item)
        db.flush()
        # 复制问题模板
        for tpl in item.templates:
            new_tpl = ProblemTemplate(
                check_item_id=new_item.id,
                title=tpl.title,
                description=tpl.description,
                hazard_level=tpl.hazard_level,
                deduct_score=tpl.deduct_score,
                rectify_suggestion=tpl.rectify_suggestion,
                rectify_days=tpl.rectify_days,
                regulation_clause=tpl.regulation_clause,
                primary_responsible=tpl.primary_responsible,
                secondary_responsible=tpl.secondary_responsible,
                sort_order=tpl.sort_order,
                status=tpl.status,
            )
            db.add(new_tpl)
        # 递归复制子项
        if item.children:
            _copy_items_recursive(db, item.children, category_id, new_item.id)


def get_system_tree(db: Session, system_id: int) -> Optional[dict]:
    """获取体系完整树结构"""
    system = get_system_by_id(db, system_id)
    if not system:
        return None

    categories_data = []
    for cat in db.query(CheckCategory).filter(
        CheckCategory.system_id == system_id, CheckCategory.deleted == False
    ).order_by(CheckCategory.sort_order).all():
        items = _build_item_tree(db, cat.id)
        categories_data.append({
            "id": cat.id,
            "name": cat.name,
            "code": cat.code,
            "sort_order": cat.sort_order,
            "description": cat.description,
            "items": items,
        })

    weights_data = []
    for w in db.query(ScoreWeightConfig).filter(
        ScoreWeightConfig.system_id == system_id, ScoreWeightConfig.deleted == False
    ).all():
        weights_data.append({
            "id": w.id,
            "system_id": w.system_id,
            "framework_type": w.framework_type,
            "module_code": w.module_code,
            "module_name": w.module_name,
            "weight": w.weight,
        })

    return {
        "id": system.id,
        "name": system.name,
        "description": system.description,
        "status": system.status,
        "version": system.version,
        "categories": categories_data,
        "weights": weights_data,
    }


def _build_item_tree(db: Session, category_id: int, parent_id: Optional[int] = None) -> List[dict]:
    """递归构建检查项树"""
    query = db.query(CheckItem).filter(
        CheckItem.category_id == category_id,
        CheckItem.deleted == False,
    )
    if parent_id is None:
        query = query.filter(CheckItem.parent_id.is_(None))
    else:
        query = query.filter(CheckItem.parent_id == parent_id)

    items = query.order_by(CheckItem.sort_order).all()
    result = []
    for item in items:
        # 获取问题模板
        templates = db.query(ProblemTemplate).filter(
            ProblemTemplate.check_item_id == item.id,
            ProblemTemplate.deleted == False,
            ProblemTemplate.status == "ENABLED",
        ).order_by(ProblemTemplate.sort_order).all()

        item_dict = {
            "id": item.id,
            "category_id": item.category_id,
            "parent_id": item.parent_id,
            "name": item.name,
            "code": item.code,
            "sort_order": item.sort_order,
            "max_score": item.max_score,
            "description": item.description,
            "module_code": item.module_code,
            "children": _build_item_tree(db, category_id, item.id),
            "templates": [
                {
                    "id": t.id,
                    "check_item_id": t.check_item_id,
                    "title": t.title,
                    "description": t.description,
                    "hazard_level": t.hazard_level,
                    "deduct_score": t.deduct_score,
                    "rectify_suggestion": t.rectify_suggestion,
                    "rectify_days": t.rectify_days,
                    "regulation_clause": t.regulation_clause,
                    "primary_responsible": t.primary_responsible,
                    "secondary_responsible": t.secondary_responsible,
                    "sort_order": t.sort_order,
                    "status": t.status,
                }
                for t in templates
            ],
        }
        result.append(item_dict)
    return result


# ========== CheckCategory ==========
def create_category(db: Session, system_id: int, data: CategoryCreate) -> CheckCategory:
    cat = CheckCategory(system_id=system_id, **data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def update_category(db: Session, cat: CheckCategory, data: CategoryUpdate) -> CheckCategory:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(cat, field, value)
    db.commit()
    db.refresh(cat)
    return cat


def delete_category(db: Session, cat: CheckCategory):
    cat.deleted = True
    db.commit()


# ========== CheckItem ==========
def create_check_item(db: Session, category_id: int, data: CheckItemCreate) -> CheckItem:
    item = CheckItem(category_id=category_id, **data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_check_item(db: Session, item: CheckItem, data: CheckItemUpdate) -> CheckItem:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


def delete_check_item(db: Session, item: CheckItem):
    item.deleted = True
    db.commit()


# ========== ProblemTemplate ==========
def create_template(db: Session, check_item_id: int, data: ProblemTemplateCreate) -> ProblemTemplate:
    tpl = ProblemTemplate(check_item_id=check_item_id, **data.model_dump())
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl


def update_template(db: Session, tpl: ProblemTemplate, data: ProblemTemplateUpdate) -> ProblemTemplate:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(tpl, field, value)
    db.commit()
    db.refresh(tpl)
    return tpl


def delete_template(db: Session, tpl: ProblemTemplate):
    tpl.deleted = True
    db.commit()


# ========== ScoreWeightConfig ==========
def get_weights(db: Session, system_id: int) -> List[ScoreWeightConfig]:
    return db.query(ScoreWeightConfig).filter(
        ScoreWeightConfig.system_id == system_id, ScoreWeightConfig.deleted == False
    ).all()


def update_weights(db: Session, system_id: int, data: WeightConfigUpdate) -> List[ScoreWeightConfig]:
    """更新权重配置（全量替换）"""
    # 删除旧配置
    db.query(ScoreWeightConfig).filter(ScoreWeightConfig.system_id == system_id).delete()
    # 创建新配置
    new_weights = []
    for w in data.weights:
        new_w = ScoreWeightConfig(
            system_id=system_id,
            framework_type=w.framework_type,
            module_code=w.module_code,
            module_name=w.module_name,
            weight=w.weight,
        )
        db.add(new_w)
        new_weights.append(new_w)
    db.commit()
    for w in new_weights:
        db.refresh(w)
    return new_weights
