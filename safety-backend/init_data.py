"""
初始化种子数据 - 安全管理巡查诊治系统
创建默认管理员、完整巡查体系、演示项目和报告
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime
from database import engine, SessionLocal, init_db
from models.base import Base
from models.user import User
from models.project import Project
from models.inspect import InspectSystem, CheckCategory, CheckItem, ProblemTemplate, ScoreWeightConfig
from models.report import DiagnosisReport, ReportCheckResult, ReportScore
from models.hazard import Hazard, HazardRecord
from utils.security import hash_password


def clear_all():
    """清空所有数据"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("数据库已重置")


def create_users(db):
    """创建默认用户"""
    users = [
        User(username="admin", hashed_password=hash_password("admin123"), real_name="系统管理员", phone="13800000001", role="ADMIN"),
        User(username="zhangwei", hashed_password=hash_password("123456"), real_name="张伟", phone="13800000002", role="PROJECT_MANAGER"),
        User(username="lina", hashed_password=hash_password("123456"), real_name="李娜", phone="13800000003", role="SUPERVISOR"),
        User(username="wangqiang", hashed_password=hash_password("123456"), real_name="王强", phone="13800000004", role="INSPECTOR"),
        User(username="zhaoli", hashed_password=hash_password("123456"), real_name="赵丽", phone="13800000005", role="INSPECTOR"),
    ]
    db.add_all(users)
    db.commit()
    for u in users:
        db.refresh(u)
    print(f"创建 {len(users)} 个用户")
    return users


def create_projects(db, users):
    """创建演示项目"""
    projects = [
        Project(
            name="深圳前海国际金融中心项目",
            code="SZQH-2024-001",
            address="深圳市南山区前海深港合作区梦海大道",
            description="总建筑面积约28万平方米，包含超高层办公楼、商业裙楼及地下室，地上58层，地下4层。",
            manager_id=users[1].id,  # 张伟
            supervisor_id=users[2].id,  # 李娜
            status="IN_PROGRESS",
            start_date="2024-01-15",
            end_date="2026-12-30",
        ),
        Project(
            name="广州琶洲数字经济产业园",
            code="GZPZ-2024-002",
            address="广州市海珠区琶洲人工智能与数字经济试验区",
            description="总建筑面积约15万平方米，包含研发办公楼、数据中心及配套设施，地上12层，地下2层。",
            manager_id=users[1].id,
            supervisor_id=users[2].id,
            status="IN_PROGRESS",
            start_date="2024-03-01",
            end_date="2025-10-31",
        ),
    ]
    db.add_all(projects)
    db.commit()
    for p in projects:
        db.refresh(p)
    print(f"创建 {len(projects)} 个项目")
    return projects


def create_inspect_system(db, users):
    """创建完整的巡查体系"""
    system = InspectSystem(
        name="特区A类（F）",
        description="适用于深圳市经济特区A类建筑工程项目，涵盖安全管理、文明施工、脚手架工程、高处作业等核心检查模块。",
        status="PUBLISHED",
        version="2.0",
        creator_id=users[0].id,
    )
    db.add(system)
    db.flush()

    # ========== 权重配置 ==========
    weights = [
        ScoreWeightConfig(system_id=system.id, framework_type="CONSTRUCTION", module_code="safety_mgmt", module_name="安全管理", weight=25),
        ScoreWeightConfig(system_id=system.id, framework_type="CONSTRUCTION", module_code="civilized", module_name="文明施工", weight=20),
        ScoreWeightConfig(system_id=system.id, framework_type="CONSTRUCTION", module_code="scaffold", module_name="脚手架工程", weight=30),
        ScoreWeightConfig(system_id=system.id, framework_type="CONSTRUCTION", module_code="height_work", module_name="高处作业", weight=25),
        ScoreWeightConfig(system_id=system.id, framework_type="SUPERVISION", module_code="safety_mgmt", module_name="安全管理", weight=30),
        ScoreWeightConfig(system_id=system.id, framework_type="SUPERVISION", module_code="civilized", module_name="文明施工", weight=20),
        ScoreWeightConfig(system_id=system.id, framework_type="SUPERVISION", module_code="scaffold", module_name="脚手架工程", weight=25),
        ScoreWeightConfig(system_id=system.id, framework_type="SUPERVISION", module_code="height_work", module_name="高处作业", weight=25),
    ]
    db.add_all(weights)
    db.flush()

    # ========== 分类1：安全管理 ==========
    cat_safety = CheckCategory(
        system_id=system.id, name="安全管理", code="A", sort_order=1,
        description="安全生产责任制、安全教育培训、安全技术交底、安全检查等管理制度的落实情况",
    )
    db.add(cat_safety)
    db.flush()

    # 安全管理 - 子项1：安全生产责任制
    item_a1 = CheckItem(category_id=cat_safety.id, name="安全生产责任制", code="A-1", sort_order=1, max_score=10, module_code="safety_mgmt",
        description="建立各级安全生产责任制，签订安全生产责任书")
    db.add(item_a1)
    db.flush()

    # 安全管理 - 子项1下的检查点
    points_a1 = [
        CheckItem(category_id=cat_safety.id, parent_id=item_a1.id, name="安全生产责任制度建立", code="A-1-1", sort_order=1, max_score=5, module_code="safety_mgmt",
            description="是否建立完善的安全生产责任制度，各级人员安全职责是否明确"),
        CheckItem(category_id=cat_safety.id, parent_id=item_a1.id, name="安全生产责任书签订", code="A-1-2", sort_order=2, max_score=5, module_code="safety_mgmt",
            description="项目部与各班组是否签订安全生产责任书，内容是否具体可操作"),
    ]
    db.add_all(points_a1)
    db.flush()

    # A-1-1 问题模板
    tpls_a1_1 = [
        ProblemTemplate(check_item_id=points_a1[0].id, title="未建立安全生产责任制度", description="项目部未建立安全生产责任制度或制度内容不完善",
            hazard_level="II", deduct_score=3, rectify_suggestion="立即编制安全生产责任制度，明确项目经理、安全员、班组长等各级人员安全职责，经审批后发布实施",
            rectify_days=7, regulation_clause="《建设工程安全生产管理条例》第二十一条", primary_responsible="项目经理", secondary_responsible="安全总监", sort_order=1),
        ProblemTemplate(check_item_id=points_a1[0].id, title="安全职责不明确", description="安全生产责任制度中各级人员安全职责不清晰，存在职责交叉或空白",
            hazard_level="III", deduct_score=2, rectify_suggestion="修订完善安全生产责任制度，细化各级人员安全职责分工",
            rectify_days=7, regulation_clause="《建筑施工企业安全生产管理机构设置及专职安全生产管理人员配备办法》", primary_responsible="安全总监", secondary_responsible="项目经理", sort_order=2),
    ]
    db.add_all(tpls_a1_1)
    db.flush()

    # A-1-2 问题模板
    tpls_a1_2 = [
        ProblemTemplate(check_item_id=points_a1[1].id, title="未签订安全生产责任书", description="项目部未与各班组签订安全生产责任书",
            hazard_level="II", deduct_score=3, rectify_suggestion="立即组织与各班组签订安全生产责任书，明确安全目标和责任",
            rectify_days=5, regulation_clause="《建设工程安全生产管理条例》第二十四条", primary_responsible="项目经理", secondary_responsible="安全总监", sort_order=1),
    ]
    db.add_all(tpls_a1_2)
    db.flush()

    # 安全管理 - 子项2：安全教育培训
    item_a2 = CheckItem(category_id=cat_safety.id, name="安全教育培训", code="A-2", sort_order=2, max_score=10, module_code="safety_mgmt",
        description="三级安全教育、特种作业人员培训、日常安全培训等")
    db.add(item_a2)
    db.flush()

    points_a2 = [
        CheckItem(category_id=cat_safety.id, parent_id=item_a2.id, name="三级安全教育", code="A-2-1", sort_order=1, max_score=4, module_code="safety_mgmt",
            description="新进场工人是否完成公司、项目、班组三级安全教育"),
        CheckItem(category_id=cat_safety.id, parent_id=item_a2.id, name="特种作业人员持证", code="A-2-2", sort_order=2, max_score=3, module_code="safety_mgmt",
            description="特种作业人员是否持有效操作证上岗"),
        CheckItem(category_id=cat_safety.id, parent_id=item_a2.id, name="日常安全培训记录", code="A-2-3", sort_order=3, max_score=3, module_code="safety_mgmt",
            description="是否定期开展安全教育培训并做好记录"),
    ]
    db.add_all(points_a2)
    db.flush()

    tpls_a2 = [
        ProblemTemplate(check_item_id=points_a2[0].id, title="新进场工人未完成三级安全教育", description="部分新进场工人未完成三级安全教育即上岗作业",
            hazard_level="I", deduct_score=4, rectify_suggestion="立即停止未完成三级安全教育人员作业，组织完成三级安全教育培训并考核合格后方可上岗",
            rectify_days=3, regulation_clause="《建设工程安全生产管理条例》第三十六条", primary_responsible="安全总监", secondary_responsible="班组长", sort_order=1),
        ProblemTemplate(check_item_id=points_a2[1].id, title="特种作业人员无证上岗", description="特种作业人员未取得有效操作证即上岗作业",
            hazard_level="I", deduct_score=3, rectify_suggestion="立即停止无证人员特种作业，安排取证培训，取得有效操作证后方可上岗",
            rectify_days=7, regulation_clause="《特种作业人员安全技术培训考核管理规定》", primary_responsible="项目经理", secondary_responsible="安全总监", sort_order=1),
        ProblemTemplate(check_item_id=points_a2[2].id, title="安全培训记录不完整", description="日常安全教育培训记录缺失或不完整",
            hazard_level="IV", deduct_score=1, rectify_suggestion="完善安全教育培训台账，确保每次培训有签到、有内容、有考核记录",
            rectify_days=5, regulation_clause="《建筑施工企业安全生产管理规范》GB50656-2011", primary_responsible="安全员", secondary_responsible="安全总监", sort_order=1),
    ]
    db.add_all(tpls_a2)
    db.flush()

    # 安全管理 - 子项3：安全技术交底
    item_a3 = CheckItem(category_id=cat_safety.id, name="安全技术交底", code="A-3", sort_order=3, max_score=10, module_code="safety_mgmt",
        description="分部分项工程安全技术交底的执行情况")
    db.add(item_a3)
    db.flush()

    points_a3 = [
        CheckItem(category_id=cat_safety.id, parent_id=item_a3.id, name="安全技术交底编制", code="A-3-1", sort_order=1, max_score=5, module_code="safety_mgmt",
            description="是否编制针对性的安全技术交底文件"),
        CheckItem(category_id=cat_safety.id, parent_id=item_a3.id, name="安全技术交底签字", code="A-3-2", sort_order=2, max_score=5, module_code="safety_mgmt",
            description="交底文件是否由交底人和被交底人签字确认"),
    ]
    db.add_all(points_a3)
    db.flush()

    tpls_a3 = [
        ProblemTemplate(check_item_id=points_a3[0].id, title="安全技术交底内容不具体", description="安全技术交底内容过于笼统，缺乏针对性",
            hazard_level="III", deduct_score=3, rectify_suggestion="重新编制安全技术交底，结合工程实际和作业环境，明确危险源和防控措施",
            rectify_days=5, regulation_clause="《建设工程安全生产管理条例》第二十七条", primary_responsible="技术负责人", secondary_responsible="安全总监", sort_order=1),
        ProblemTemplate(check_item_id=points_a3[1].id, title="交底签字手续不全", description="安全技术交底缺少被交底人签字确认",
            hazard_level="III", deduct_score=2, rectify_suggestion="补全安全技术交底签字手续，确保所有参与作业人员签字确认",
            rectify_days=3, regulation_clause="《建设工程安全生产管理条例》第二十七条", primary_responsible="班组长", secondary_responsible="安全员", sort_order=1),
    ]
    db.add_all(tpls_a3)
    db.flush()

    # ========== 分类2：文明施工 ==========
    cat_civilized = CheckCategory(
        system_id=system.id, name="文明施工", code="B", sort_order=2,
        description="施工现场围挡、场地硬化、材料堆放、临时设施、扬尘控制等文明施工要求",
    )
    db.add(cat_civilized)
    db.flush()

    item_b1 = CheckItem(category_id=cat_civilized.id, name="现场围挡与封闭管理", code="B-1", sort_order=1, max_score=8, module_code="civilized",
        description="施工现场围挡设置、封闭管理执行情况")
    db.add(item_b1)
    db.flush()

    points_b1 = [
        CheckItem(category_id=cat_civilized.id, parent_id=item_b1.id, name="围挡设置", code="B-1-1", sort_order=1, max_score=4, module_code="civilized",
            description="围挡高度、材质、稳定性是否符合要求"),
        CheckItem(category_id=cat_civilized.id, parent_id=item_b1.id, name="封闭管理", code="B-1-2", sort_order=2, max_score=4, module_code="civilized",
            description="施工现场出入口管理、门卫制度执行情况"),
    ]
    db.add_all(points_b1)
    db.flush()

    tpls_b1 = [
        ProblemTemplate(check_item_id=points_b1[0].id, title="围挡高度不足", description="施工现场围挡高度未达到规定要求（市区不低于2.5m）",
            hazard_level="III", deduct_score=2, rectify_suggestion="立即加高围挡至规定高度，确保围挡稳固、整洁",
            rectify_days=5, regulation_clause="《建筑施工安全检查标准》JGJ59-2011", primary_responsible="项目经理", secondary_responsible="施工员", sort_order=1),
        ProblemTemplate(check_item_id=points_b1[1].id, title="出入口管理不规范", description="施工现场出入口无门卫或门卫管理不严格",
            hazard_level="IV", deduct_score=1, rectify_suggestion="完善门卫管理制度，安排专人值班，做好进出人员登记",
            rectify_days=3, regulation_clause="《建筑施工安全检查标准》JGJ59-2011", primary_responsible="安全员", secondary_responsible="项目经理", sort_order=1),
    ]
    db.add_all(tpls_b1)
    db.flush()

    item_b2 = CheckItem(category_id=cat_civilized.id, name="材料堆放与场地管理", code="B-2", sort_order=2, max_score=8, module_code="civilized",
        description="建筑材料堆放、场地硬化、排水等")
    db.add(item_b2)
    db.flush()

    points_b2 = [
        CheckItem(category_id=cat_civilized.id, parent_id=item_b2.id, name="材料堆放", code="B-2-1", sort_order=1, max_score=4, module_code="civilized",
            description="建筑材料是否按规格分类整齐堆放，标识是否清晰"),
        CheckItem(category_id=cat_civilized.id, parent_id=item_b2.id, name="场地硬化与排水", code="B-2-2", sort_order=2, max_score=4, module_code="civilized",
            description="主要道路是否硬化，排水设施是否完善"),
    ]
    db.add_all(points_b2)
    db.flush()

    tpls_b2 = [
        ProblemTemplate(check_item_id=points_b2[0].id, title="材料堆放混乱", description="现场建筑材料堆放不整齐，未分类标识",
            hazard_level="IV", deduct_score=2, rectify_suggestion="立即整理材料堆放区域，分类码放并设置标识牌",
            rectify_days=3, regulation_clause="《建筑施工安全检查标准》JGJ59-2011", primary_responsible="材料员", secondary_responsible="施工员", sort_order=1),
        ProblemTemplate(check_item_id=points_b2[1].id, title="场地积水严重", description="施工现场排水不畅，存在大面积积水",
            hazard_level="III", deduct_score=2, rectify_suggestion="清理排水沟渠，增设临时排水设施，确保场地排水畅通",
            rectify_days=5, regulation_clause="《建筑施工安全检查标准》JGJ59-2011", primary_responsible="施工员", secondary_responsible="项目经理", sort_order=1),
    ]
    db.add_all(tpls_b2)
    db.flush()

    item_b3 = CheckItem(category_id=cat_civilized.id, name="扬尘控制与环境保护", code="B-3", sort_order=3, max_score=4, module_code="civilized",
        description="扬尘控制措施、噪音控制、污水排放等")
    db.add(item_b3)
    db.flush()

    points_b3 = [
        CheckItem(category_id=cat_civilized.id, parent_id=item_b3.id, name="扬尘控制措施", code="B-3-1", sort_order=1, max_score=2, module_code="civilized",
            description="是否采取洒水、覆盖等扬尘控制措施"),
        CheckItem(category_id=cat_civilized.id, parent_id=item_b3.id, name="噪音控制", code="B-3-2", sort_order=2, max_score=2, module_code="civilized",
            description="是否采取噪音控制措施，是否遵守施工时间规定"),
    ]
    db.add_all(points_b3)
    db.flush()

    tpls_b3 = [
        ProblemTemplate(check_item_id=points_b3[0].id, title="扬尘控制不到位", description="施工现场未采取有效扬尘控制措施，裸土未覆盖",
            hazard_level="III", deduct_score=2, rectify_suggestion="立即对裸土进行覆盖，安排专人定时洒水降尘",
            rectify_days=3, regulation_clause="《建设工程施工现场环境与卫生标准》JGJ146-2013", primary_responsible="施工员", secondary_responsible="安全员", sort_order=1),
    ]
    db.add_all(tpls_b3)
    db.flush()

    # ========== 分类3：脚手架工程 ==========
    cat_scaffold = CheckCategory(
        system_id=system.id, name="脚手架工程", code="C", sort_order=3,
        description="落地式脚手架、悬挑式脚手架、附着式升降脚手架等搭设与使用安全",
    )
    db.add(cat_scaffold)
    db.flush()

    item_c1 = CheckItem(category_id=cat_scaffold.id, name="落地式脚手架", code="C-1", sort_order=1, max_score=12, module_code="scaffold",
        description="落地式脚手架搭设、验收、使用情况")
    db.add(item_c1)
    db.flush()

    points_c1 = [
        CheckItem(category_id=cat_scaffold.id, parent_id=item_c1.id, name="基础与底座", code="C-1-1", sort_order=1, max_score=4, module_code="scaffold",
            description="脚手架基础是否平整夯实，底座、垫板是否设置符合要求"),
        CheckItem(category_id=cat_scaffold.id, parent_id=item_c1.id, name="架体搭设", code="C-1-2", sort_order=2, max_score=4, module_code="scaffold",
            description="立杆间距、步距、连墙件设置是否符合方案要求"),
        CheckItem(category_id=cat_scaffold.id, parent_id=item_c1.id, name="防护设施", code="C-1-3", sort_order=3, max_score=4, module_code="scaffold",
            description="脚手板铺设、防护栏杆、踢脚板、安全网设置是否符合要求"),
    ]
    db.add_all(points_c1)
    db.flush()

    tpls_c1 = [
        ProblemTemplate(check_item_id=points_c1[0].id, title="脚手架基础不牢固", description="脚手架基础未平整夯实或存在积水、松软现象",
            hazard_level="I", deduct_score=4, rectify_suggestion="立即停止脚手架作业，对基础进行加固处理，确保基础平整、夯实、排水畅通",
            rectify_days=3, regulation_clause="《建筑施工扣件式钢管脚手架安全技术规范》JGJ130-2011", primary_responsible="架子工班组长", secondary_responsible="技术负责人", sort_order=1),
        ProblemTemplate(check_item_id=points_c1[1].id, title="连墙件设置不符合要求", description="脚手架连墙件设置数量不足或连接方式不正确",
            hazard_level="I", deduct_score=4, rectify_suggestion="立即按方案要求补设连墙件，确保连墙件间距和连接方式符合规范",
            rectify_days=3, regulation_clause="《建筑施工扣件式钢管脚手架安全技术规范》JGJ130-2011 第6.4条", primary_responsible="架子工班组长", secondary_responsible="安全总监", sort_order=1),
        ProblemTemplate(check_item_id=points_c1[2].id, title="安全网设置不严密", description="脚手架外侧安全网存在破损或绑扎不牢固",
            hazard_level="II", deduct_score=2, rectify_suggestion="立即更换破损安全网，重新绑扎确保严密牢固",
            rectify_days=2, regulation_clause="《建筑施工安全检查标准》JGJ59-2011", primary_responsible="架子工班组长", secondary_responsible="安全员", sort_order=1),
    ]
    db.add_all(tpls_c1)
    db.flush()

    item_c2 = CheckItem(category_id=cat_scaffold.id, name="悬挑式脚手架", code="C-2", sort_order=2, max_score=10, module_code="scaffold",
        description="悬挑式脚手架搭设与使用安全")
    db.add(item_c2)
    db.flush()

    points_c2 = [
        CheckItem(category_id=cat_scaffold.id, parent_id=item_c2.id, name="悬挑梁设置", code="C-2-1", sort_order=1, max_score=5, module_code="scaffold",
            description="悬挑梁型号、锚固长度、间距是否符合方案"),
        CheckItem(category_id=cat_scaffold.id, parent_id=item_c2.id, name="架体防护", code="C-2-2", sort_order=2, max_score=5, module_code="scaffold",
            description="架体高度、防护栏杆、脚手板铺设等是否符合要求"),
    ]
    db.add_all(points_c2)
    db.flush()

    tpls_c2 = [
        ProblemTemplate(check_item_id=points_c2[0].id, title="悬挑梁锚固长度不足", description="悬挑钢梁锚固端长度不足设计要求的1.25倍",
            hazard_level="I", deduct_score=5, rectify_suggestion="立即停止使用该段脚手架，按方案要求重新设置悬挑梁，确保锚固长度满足要求",
            rectify_days=5, regulation_clause="《建筑施工扣件式钢管脚手架安全技术规范》JGJ130-2011", primary_responsible="技术负责人", secondary_responsible="项目经理", sort_order=1),
        ProblemTemplate(check_item_id=points_c2[1].id, title="防护栏杆缺失", description="悬挑脚手架作业层外侧防护栏杆缺失或高度不足",
            hazard_level="II", deduct_score=3, rectify_suggestion="立即补设防护栏杆，上杆高度1.2m，中杆0.6m，并设置挡脚板",
            rectify_days=2, regulation_clause="《建筑施工高处作业安全技术规范》JGJ80-2016", primary_responsible="架子工班组长", secondary_responsible="安全员", sort_order=1),
    ]
    db.add_all(tpls_c2)
    db.flush()

    item_c3 = CheckItem(category_id=cat_scaffold.id, name="脚手架验收与使用", code="C-3", sort_order=3, max_score=8, module_code="scaffold",
        description="脚手架搭设完毕验收、使用过程中的检查")
    db.add(item_c3)
    db.flush()

    points_c3 = [
        CheckItem(category_id=cat_scaffold.id, parent_id=item_c3.id, name="搭设验收", code="C-3-1", sort_order=1, max_score=4, module_code="scaffold",
            description="脚手架搭设完毕是否组织验收并挂牌"),
        CheckItem(category_id=cat_scaffold.id, parent_id=item_c3.id, name="使用管理", code="C-3-2", sort_order=2, max_score=4, module_code="scaffold",
            description="是否超载使用，是否擅自拆除杆件"),
    ]
    db.add_all(points_c3)
    db.flush()

    tpls_c3 = [
        ProblemTemplate(check_item_id=points_c3[0].id, title="未经验收即投入使用", description="脚手架搭设完毕未组织验收即投入使用",
            hazard_level="II", deduct_score=4, rectify_suggestion="立即停止使用，组织监理、施工、搭设单位联合验收，合格后方可使用",
            rectify_days=2, regulation_clause="《建筑施工扣件式钢管脚手架安全技术规范》JGJ130-2011 第8.2条", primary_responsible="项目经理", secondary_responsible="安全总监", sort_order=1),
        ProblemTemplate(check_item_id=points_c3[1].id, title="脚手架超载使用", description="脚手架上堆放材料过多，超过允许荷载",
            hazard_level="II", deduct_score=3, rectify_suggestion="立即清理超载材料，严格控制脚手架上的荷载，设置限载标志",
            rectify_days=1, regulation_clause="《建筑施工扣件式钢管脚手架安全技术规范》JGJ130-2011", primary_responsible="施工员", secondary_responsible="安全员", sort_order=1),
    ]
    db.add_all(tpls_c3)
    db.flush()

    # ========== 分类4：高处作业 ==========
    cat_height = CheckCategory(
        system_id=system.id, name="高处作业", code="D", sort_order=4,
        description="临边防护、洞口防护、攀登作业、悬空作业等高处作业安全",
    )
    db.add(cat_height)
    db.flush()

    item_d1 = CheckItem(category_id=cat_height.id, name="临边防护", code="D-1", sort_order=1, max_score=10, module_code="height_work",
        description="基坑周边、楼层周边、屋面周边、楼梯口等临边防护")
    db.add(item_d1)
    db.flush()

    points_d1 = [
        CheckItem(category_id=cat_height.id, parent_id=item_d1.id, name="基坑周边防护", code="D-1-1", sort_order=1, max_score=3, module_code="height_work",
            description="基坑周边是否设置防护栏杆"),
        CheckItem(category_id=cat_height.id, parent_id=item_d1.id, name="楼层临边防护", code="D-1-2", sort_order=2, max_score=4, module_code="height_work",
            description="楼层临边是否设置防护栏杆和安全网"),
        CheckItem(category_id=cat_height.id, parent_id=item_d1.id, name="楼梯口防护", code="D-1-3", sort_order=3, max_score=3, module_code="height_work",
            description="楼梯口是否设置防护栏杆或盖板"),
    ]
    db.add_all(points_d1)
    db.flush()

    tpls_d1 = [
        ProblemTemplate(check_item_id=points_d1[0].id, title="基坑周边无防护", description="基坑周边未设置防护栏杆或防护栏杆不符合要求",
            hazard_level="I", deduct_score=3, rectify_suggestion="立即在基坑周边设置防护栏杆，上杆高度1.2m，夜间设置警示灯",
            rectify_days=1, regulation_clause="《建筑施工高处作业安全技术规范》JGJ80-2016 第4.2条", primary_responsible="施工员", secondary_responsible="安全员", sort_order=1),
        ProblemTemplate(check_item_id=points_d1[1].id, title="楼层临边防护缺失", description="楼层临边未设置防护栏杆，存在坠落风险",
            hazard_level="I", deduct_score=4, rectify_suggestion="立即设置楼层临边防护栏杆，高度不低于1.2m，底部设不低于18cm挡脚板",
            rectify_days=1, regulation_clause="《建筑施工高处作业安全技术规范》JGJ80-2016 第4.3条", primary_responsible="施工员", secondary_responsible="安全总监", sort_order=1),
        ProblemTemplate(check_item_id=points_d1[2].id, title="楼梯口未设防护", description="楼梯口未设置防护栏杆或防护门",
            hazard_level="II", deduct_score=2, rectify_suggestion="立即在楼梯口设置防护栏杆或定型化防护门",
            rectify_days=2, regulation_clause="《建筑施工高处作业安全技术规范》JGJ80-2016", primary_responsible="施工员", secondary_responsible="安全员", sort_order=1),
    ]
    db.add_all(tpls_d1)
    db.flush()

    item_d2 = CheckItem(category_id=cat_height.id, name="洞口防护", code="D-2", sort_order=2, max_score=8, module_code="height_work",
        description="预留洞口、电梯井口等洞口防护")
    db.add(item_d2)
    db.flush()

    points_d2 = [
        CheckItem(category_id=cat_height.id, parent_id=item_d2.id, name="预留洞口防护", code="D-2-1", sort_order=1, max_score=4, module_code="height_work",
            description="水平孔洞是否设置盖板或防护栏杆"),
        CheckItem(category_id=cat_height.id, parent_id=item_d2.id, name="电梯井口防护", code="D-2-2", sort_order=2, max_score=4, module_code="height_work",
            description="电梯井口是否设置防护门，井内是否设置水平防护"),
    ]
    db.add_all(points_d2)
    db.flush()

    tpls_d2 = [
        ProblemTemplate(check_item_id=points_d2[0].id, title="预留洞口未覆盖", description="楼板预留洞口未设置盖板或防护栏杆",
            hazard_level="I", deduct_score=4, rectify_suggestion="立即用盖板覆盖预留洞口并固定，或设置防护栏杆和警示标志",
            rectify_days=1, regulation_clause="《建筑施工高处作业安全技术规范》JGJ80-2016 第4.1条", primary_responsible="施工员", secondary_responsible="安全员", sort_order=1),
        ProblemTemplate(check_item_id=points_d2[1].id, title="电梯井口无防护门", description="电梯井口未设置定型化防护门或防护门未锁闭",
            hazard_level="I", deduct_score=4, rectify_suggestion="立即安装定型化防护门并加锁，井内每隔两层设置水平安全网",
            rectify_days=2, regulation_clause="《建筑施工高处作业安全技术规范》JGJ80-2016 第4.1条", primary_responsible="施工员", secondary_responsible="安全总监", sort_order=1),
    ]
    db.add_all(tpls_d2)
    db.flush()

    item_d3 = CheckItem(category_id=cat_height.id, name="安全带与个人防护", code="D-3", sort_order=3, max_score=7, module_code="height_work",
        description="安全带使用、安全帽佩戴等个人防护用品")
    db.add(item_d3)
    db.flush()

    points_d3 = [
        CheckItem(category_id=cat_height.id, parent_id=item_d3.id, name="安全带使用", code="D-3-1", sort_order=1, max_score=4, module_code="height_work",
            description="高处作业人员是否正确佩戴和使用安全带"),
        CheckItem(category_id=cat_height.id, parent_id=item_d3.id, name="安全帽佩戴", code="D-3-2", sort_order=2, max_score=3, module_code="height_work",
            description="施工人员是否正确佩戴安全帽"),
    ]
    db.add_all(points_d3)
    db.flush()

    tpls_d3 = [
        ProblemTemplate(check_item_id=points_d3[0].id, title="高处作业未系安全带", description="高处作业人员未佩戴或未正确使用安全带",
            hazard_level="I", deduct_score=4, rectify_suggestion="立即停止作业，对作业人员进行安全教育，正确佩戴安全带后方可作业",
            rectify_days=1, regulation_clause="《建筑施工高处作业安全技术规范》JGJ80-2016", primary_responsible="班组长", secondary_responsible="安全员", sort_order=1),
        ProblemTemplate(check_item_id=points_d3[1].id, title="安全帽佩戴不规范", description="施工人员未佩戴安全帽或佩戴方式不正确",
            hazard_level="III", deduct_score=2, rectify_suggestion="立即纠正安全帽佩戴方式，系紧下颏带，对违规人员进行安全教育",
            rectify_days=1, regulation_clause="《安全帽》GB2811-2019", primary_responsible="班组长", secondary_responsible="安全员", sort_order=1),
    ]
    db.add_all(tpls_d3)
    db.flush()

    db.commit()
    db.refresh(system)
    print(f"创建巡查体系：{system.name}（ID: {system.id}）")

    # 返回所有三级检查点ID用于创建报告
    all_check_items = db.query(CheckItem).filter(
        CheckItem.deleted == False,
        CheckItem.parent_id.isnot(None),
    ).all()

    # 获取叶子节点（三级检查点：有parent_id的检查项）
    leaf_items = db.query(CheckItem).filter(
        CheckItem.deleted == False,
        CheckItem.parent_id.isnot(None),
    ).all()

    return system, leaf_items


def create_demo_report(db, projects, system, check_items, users):
    """创建演示报告"""
    report = DiagnosisReport(
        project_id=projects[0].id,
        system_id=system.id,
        title="深圳前海国际金融中心项目-2024年4月安全巡查诊断报告",
        inspector_id=users[3].id,  # 王强
        inspect_date="2024-04-15",
        status="DRAFT",
        summary="本次巡查重点检查了安全管理、文明施工、脚手架工程和高处作业四个方面，总体情况良好，但存在部分安全隐患需要整改。",
    )
    db.add(report)
    db.flush()

    # 获取所有问题模板
    all_templates = db.query(ProblemTemplate).filter(ProblemTemplate.deleted == False).all()
    tpl_map = {}
    for t in all_templates:
        if t.check_item_id not in tpl_map:
            tpl_map[t.check_item_id] = []
        tpl_map[t.check_item_id].append(t)

    # 为每个检查点创建检查结果（大部分正常，部分有问题，少量甩项）
    check_results = []
    for i, item in enumerate(check_items):
        templates = tpl_map.get(item.id, [])
        if i % 7 == 5:  # 约14%甩项
            status = "SKIPPED"
            tpl_id = None
            deduct = 0
        elif i % 7 == 3 and templates:  # 约14%有问题
            status = "PROBLEM"
            tpl = templates[0]
            tpl_id = tpl.id
            deduct = tpl.deduct_score
        else:  # 其余正常
            status = "NORMAL"
            tpl_id = None
            deduct = 0

        actual = item.max_score if status == "NORMAL" else (max(0, item.max_score - deduct) if status == "PROBLEM" else 0)

        result = ReportCheckResult(
            report_id=report.id,
            check_item_id=item.id,
            check_status=status,
            problem_template_id=tpl_id,
            deduct_score=deduct,
            actual_score=actual,
        )
        check_results.append(result)

    db.add_all(check_results)
    db.commit()

    # 计算评分
    from services.report_service import calculate_score
    score_result = calculate_score(db, report.id, "CONSTRUCTION")

    print(f"创建演示报告（ID: {report.id}），总分: {score_result.total_score}，得分率: {score_result.score_rate}%，等级: {score_result.grade}")

    # 创建隐患（从有问题的检查结果中生成）
    problem_results = [r for r in check_results if r.check_status == "PROBLEM"]
    for r in problem_results[:3]:  # 取前3个问题创建隐患
        item = db.query(CheckItem).filter(CheckItem.id == r.check_item_id).first()
        tpl = db.query(ProblemTemplate).filter(ProblemTemplate.id == r.problem_template_id).first() if r.problem_template_id else None
        if tpl:
            hazard = Hazard(
                project_id=projects[0].id,
                report_id=report.id,
                check_item_id=r.check_item_id,
                problem_template_id=tpl.id,
                title=tpl.title,
                description=tpl.description,
                hazard_level=tpl.hazard_level,
                status="ASSIGNED",
                rectify_deadline="2024-04-25",
                rectify_suggestion=tpl.rectify_suggestion,
                responsible_person=tpl.primary_responsible,
                location="施工现场各区域",
            )
            db.add(hazard)
            db.flush()

            # 创建派发记录
            record = HazardRecord(
                hazard_id=hazard.id,
                operator_id=users[3].id,
                action="ASSIGN",
                content=f"巡查发现隐患，派发给 {tpl.primary_responsible} 整改，期限 {tpl.rectify_days} 天",
            )
            db.add(record)

    db.commit()
    print(f"创建 {len(problem_results[:3])} 条隐患记录")
    return report


def main():
    print("=" * 60)
    print("安全管理巡查诊治系统 - 初始化种子数据")
    print("=" * 60)

    # 初始化数据库
    clear_all()
    db = SessionLocal()

    try:
        # 创建用户
        users = create_users(db)
        print(f"  管理员账号: admin / admin123")
        print(f"  检查员账号: wangqiang / 123456")

        # 创建项目
        projects = create_projects(db, users)

        # 创建巡查体系
        system, check_items = create_inspect_system(db, users)

        # 创建演示报告
        report = create_demo_report(db, projects, system, check_items, users)

        print("=" * 60)
        print("初始化完成！")
        print(f"  用户数: {len(users)}")
        print(f"  项目数: {len(projects)}")
        print(f"  体系数: 1 ({system.name})")
        print(f"  检查项数: {len(check_items)}")
        print(f"  报告数: 1")
        print("=" * 60)

    except Exception as e:
        print(f"初始化失败: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()
