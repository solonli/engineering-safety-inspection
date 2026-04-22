from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.inspect import (
    InspectSystemCreate, InspectSystemUpdate, InspectSystemOut,
    CategoryCreate, CategoryUpdate,
    CheckItemCreate, CheckItemUpdate,
    ProblemTemplateCreate, ProblemTemplateUpdate,
    WeightConfigUpdate,
)
from schemas.common import ApiResponse, PaginatedResponse
from models.inspect import CheckCategory, CheckItem, ProblemTemplate
from models.user import User
from utils.deps import get_current_user
from services import inspect_service

router = APIRouter(prefix="/api/v1", tags=["巡查体系"])


# ========== 体系 CRUD ==========
@router.get("/inspect-systems", summary="体系列表")
def list_systems(
    page: int = 1,
    page_size: int = 20,
    keyword: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = inspect_service.get_system_list(db, page, page_size, keyword)
    return PaginatedResponse.success(
        items=[InspectSystemOut.model_validate(s).model_dump() for s in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("/inspect-systems", summary="创建体系")
def create_system(
    req: InspectSystemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    system = inspect_service.create_system(db, req, current_user.id)
    return ApiResponse.success(data=InspectSystemOut.model_validate(system).model_dump(), message="创建成功")


@router.get("/inspect-systems/{system_id}", summary="体系详情")
def get_system(system_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    system = inspect_service.get_system_by_id(db, system_id)
    if not system:
        return ApiResponse.error(code=404, message="体系不存在")
    return ApiResponse.success(data=InspectSystemOut.model_validate(system).model_dump())


@router.put("/inspect-systems/{system_id}", summary="更新体系")
def update_system(
    system_id: int,
    req: InspectSystemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    system = inspect_service.get_system_by_id(db, system_id)
    if not system:
        return ApiResponse.error(code=404, message="体系不存在")
    system = inspect_service.update_system(db, system, req)
    return ApiResponse.success(data=InspectSystemOut.model_validate(system).model_dump(), message="更新成功")


@router.delete("/inspect-systems/{system_id}", summary="删除体系")
def delete_system(system_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    system = inspect_service.get_system_by_id(db, system_id)
    if not system:
        return ApiResponse.error(code=404, message="体系不存在")
    inspect_service.delete_system(db, system)
    return ApiResponse.success(message="删除成功")


@router.post("/inspect-systems/{system_id}/copy", summary="复制体系")
def copy_system(system_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    system = inspect_service.get_system_by_id(db, system_id)
    if not system:
        return ApiResponse.error(code=404, message="体系不存在")
    new_system = inspect_service.copy_system(db, system, current_user.id)
    return ApiResponse.success(data=InspectSystemOut.model_validate(new_system).model_dump(), message="复制成功")


@router.get("/inspect-systems/{system_id}/tree", summary="获取检查项树")
def get_system_tree(system_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tree = inspect_service.get_system_tree(db, system_id)
    if not tree:
        return ApiResponse.error(code=404, message="体系不存在")
    return ApiResponse.success(data=tree)


# ========== 分类 CRUD ==========
@router.post("/inspect-systems/{system_id}/categories", summary="创建分类")
def create_category(
    system_id: int,
    req: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    system = inspect_service.get_system_by_id(db, system_id)
    if not system:
        return ApiResponse.error(code=404, message="体系不存在")
    cat = inspect_service.create_category(db, system_id, req)
    return ApiResponse.success(data={"id": cat.id, "name": cat.name, "code": cat.code, "sort_order": cat.sort_order}, message="创建成功")


@router.put("/inspect-systems/{system_id}/categories/{cat_id}", summary="更新分类")
def update_category(
    system_id: int,
    cat_id: int,
    req: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cat = db.query(CheckCategory).filter(CheckCategory.id == cat_id, CheckCategory.deleted == False).first()
    if not cat or cat.system_id != system_id:
        return ApiResponse.error(code=404, message="分类不存在")
    cat = inspect_service.update_category(db, cat, req)
    return ApiResponse.success(data={"id": cat.id, "name": cat.name}, message="更新成功")


@router.delete("/inspect-systems/{system_id}/categories/{cat_id}", summary="删除分类")
def delete_category(
    system_id: int,
    cat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cat = db.query(CheckCategory).filter(CheckCategory.id == cat_id, CheckCategory.deleted == False).first()
    if not cat or cat.system_id != system_id:
        return ApiResponse.error(code=404, message="分类不存在")
    inspect_service.delete_category(db, cat)
    return ApiResponse.success(message="删除成功")


# ========== 检查项 CRUD ==========
@router.post("/inspect-systems/{system_id}/categories/{cat_id}/items", summary="创建检查项")
def create_check_item(
    system_id: int,
    cat_id: int,
    req: CheckItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cat = db.query(CheckCategory).filter(CheckCategory.id == cat_id, CheckCategory.deleted == False).first()
    if not cat or cat.system_id != system_id:
        return ApiResponse.error(code=404, message="分类不存在")
    item = inspect_service.create_check_item(db, cat_id, req)
    return ApiResponse.success(data={"id": item.id, "name": item.name}, message="创建成功")


@router.put("/inspect-systems/{system_id}/categories/{cat_id}/items/{item_id}", summary="更新检查项")
def update_check_item(
    system_id: int,
    cat_id: int,
    item_id: int,
    req: CheckItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.query(CheckItem).filter(CheckItem.id == item_id, CheckItem.deleted == False).first()
    if not item or item.category_id != cat_id:
        return ApiResponse.error(code=404, message="检查项不存在")
    item = inspect_service.update_check_item(db, item, req)
    return ApiResponse.success(data={"id": item.id, "name": item.name}, message="更新成功")


@router.delete("/inspect-systems/{system_id}/categories/{cat_id}/items/{item_id}", summary="删除检查项")
def delete_check_item(
    system_id: int,
    cat_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.query(CheckItem).filter(CheckItem.id == item_id, CheckItem.deleted == False).first()
    if not item or item.category_id != cat_id:
        return ApiResponse.error(code=404, message="检查项不存在")
    inspect_service.delete_check_item(db, item)
    return ApiResponse.success(message="删除成功")


# ========== 问题模板 CRUD ==========
@router.post("/check-items/{item_id}/templates", summary="创建问题模板")
def create_template(
    item_id: int,
    req: ProblemTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.query(CheckItem).filter(CheckItem.id == item_id, CheckItem.deleted == False).first()
    if not item:
        return ApiResponse.error(code=404, message="检查项不存在")
    tpl = inspect_service.create_template(db, item_id, req)
    return ApiResponse.success(data={"id": tpl.id, "title": tpl.title}, message="创建成功")


@router.put("/check-items/{item_id}/templates/{tpl_id}", summary="更新问题模板")
def update_template(
    item_id: int,
    tpl_id: int,
    req: ProblemTemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tpl = db.query(ProblemTemplate).filter(
        ProblemTemplate.id == tpl_id,
        ProblemTemplate.check_item_id == item_id,
        ProblemTemplate.deleted == False,
    ).first()
    if not tpl:
        return ApiResponse.error(code=404, message="问题模板不存在")
    tpl = inspect_service.update_template(db, tpl, req)
    return ApiResponse.success(data={"id": tpl.id, "title": tpl.title}, message="更新成功")


@router.delete("/check-items/{item_id}/templates/{tpl_id}", summary="删除问题模板")
def delete_template(
    item_id: int,
    tpl_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tpl = db.query(ProblemTemplate).filter(
        ProblemTemplate.id == tpl_id,
        ProblemTemplate.check_item_id == item_id,
        ProblemTemplate.deleted == False,
    ).first()
    if not tpl:
        return ApiResponse.error(code=404, message="问题模板不存在")
    inspect_service.delete_template(db, tpl)
    return ApiResponse.success(message="删除成功")


# ========== 权重配置 ==========
@router.get("/inspect-systems/{system_id}/weights", summary="获取权重配置")
def get_weights(system_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    system = inspect_service.get_system_by_id(db, system_id)
    if not system:
        return ApiResponse.error(code=404, message="体系不存在")
    weights = inspect_service.get_weights(db, system_id)
    return ApiResponse.success(data=[
        {
            "id": w.id,
            "framework_type": w.framework_type,
            "module_code": w.module_code,
            "module_name": w.module_name,
            "weight": w.weight,
        }
        for w in weights
    ])


@router.put("/inspect-systems/{system_id}/weights", summary="更新权重配置")
def update_weights(
    system_id: int,
    req: WeightConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    system = inspect_service.get_system_by_id(db, system_id)
    if not system:
        return ApiResponse.error(code=404, message="体系不存在")
    weights = inspect_service.update_weights(db, system_id, req)
    return ApiResponse.success(data=[
        {
            "id": w.id,
            "framework_type": w.framework_type,
            "module_code": w.module_code,
            "module_name": w.module_name,
            "weight": w.weight,
        }
        for w in weights
    ], message="更新成功")
