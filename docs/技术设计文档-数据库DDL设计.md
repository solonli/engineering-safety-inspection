# 安全管理巡查诊治系统 - 数据库DDL设计文档

## 一、文档概述

### 1.1 系统背景
安全管理巡查诊治系统，采用SaaS多租户模式。每个租户拥有独立数据库实例，共享元数据库（safety_master）存储租户信息和数据源路由。

### 1.2 技术规范

| 项目 | 规范 |
|------|------|
| 数据库版本 | MySQL 8.0 |
| 字符集 | utf8mb4 |
| 排序规则 | utf8mb4_general_ci |
| 存储引擎 | InnoDB |
| 主键策略 | BIGINT 自增 |
| 逻辑删除 | deleted 字段（0-未删除，1-已删除） |
| 多租户 | tenant_id 字段（元数据库除外） |

### 1.3 公共字段说明

每个业务表均包含以下公共字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 自增主键 |
| create_time | DATETIME | 创建时间 |
| update_time | DATETIME | 更新时间 |
| create_by | BIGINT | 创建人ID |
| update_by | BIGINT | 更新人ID |
| deleted | TINYINT | 逻辑删除（0-未删除，1-已删除） |
| tenant_id | BIGINT | 租户ID（元数据库除外） |

### 1.4 数据库划分

| 数据库 | 说明 | 包含表 |
|--------|------|--------|
| safety_master | 共享元数据库 | sys_tenant, sys_tenant_datasource |
| safety_tenant_{tenantId} | 租户业务数据库（每个租户独立） | 其余32张业务表 |

---

## 二、元数据库 safety_master（共享）

```sql
-- ================================================================
-- 创建元数据库
-- ================================================================
CREATE DATABASE IF NOT EXISTS `safety_master`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_general_ci;

USE `safety_master`;
```

### 2.1 租户表

```sql
-- ================================
-- 表名：sys_tenant
-- 描述：租户表，存储所有租户的基本信息和状态
-- ================================
CREATE TABLE `sys_tenant` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `tenant_name` VARCHAR(100) NOT NULL COMMENT '租户名称',
  `tenant_code` VARCHAR(50) NOT NULL COMMENT '租户编码（唯一标识，如：TENANT_001）',
  `contact_name` VARCHAR(50) DEFAULT NULL COMMENT '联系人姓名',
  `contact_phone` VARCHAR(20) DEFAULT NULL COMMENT '联系电话',
  `contact_email` VARCHAR(100) DEFAULT NULL COMMENT '联系邮箱',
  `domain` VARCHAR(200) DEFAULT NULL COMMENT '租户域名（用于域名路由）',
  `logo` VARCHAR(500) DEFAULT NULL COMMENT '租户Logo地址',
  `address` VARCHAR(500) DEFAULT NULL COMMENT '租户地址',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '租户状态（0-禁用，1-正常，2-过期，3-试用中）',
  `expire_time` DATETIME DEFAULT NULL COMMENT '过期时间',
  `max_user_count` INT DEFAULT NULL COMMENT '最大用户数量限制',
  `max_project_count` INT DEFAULT NULL COMMENT '最大项目数量限制',
  `package_type` VARCHAR(30) DEFAULT NULL COMMENT '套餐类型（BASIC-基础版，STANDARD-标准版，PROFESSIONAL-专业版）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_tenant_code` (`tenant_code`) COMMENT '租户编码唯一索引',
  UNIQUE KEY `uk_domain` (`domain`) COMMENT '域名唯一索引',
  KEY `idx_status` (`status`) COMMENT '状态索引',
  KEY `idx_tenant_name` (`tenant_name`) COMMENT '租户名称索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='租户表';
```

### 2.2 租户数据源配置表

```sql
-- ================================
-- 表名：sys_tenant_datasource
-- 描述：租户数据源配置表，存储每个租户的数据库连接信息，用于动态数据源路由
-- ================================
CREATE TABLE `sys_tenant_datasource` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  `db_name` VARCHAR(100) NOT NULL COMMENT '数据库名称（如：safety_tenant_1001）',
  `db_host` VARCHAR(200) NOT NULL COMMENT '数据库主机地址',
  `db_port` INT NOT NULL DEFAULT 3306 COMMENT '数据库端口',
  `db_username` VARCHAR(100) NOT NULL COMMENT '数据库用户名',
  `db_password` VARCHAR(500) NOT NULL COMMENT '数据库密码（加密存储）',
  `driver_class_name` VARCHAR(200) NOT NULL DEFAULT 'com.mysql.cj.jdbc.Driver' COMMENT '驱动类名',
  `jdbc_url` VARCHAR(500) NOT NULL COMMENT '完整JDBC连接URL',
  `connection_pool_type` VARCHAR(30) DEFAULT 'HikariCP' COMMENT '连接池类型',
  `max_pool_size` INT DEFAULT 20 COMMENT '最大连接池大小',
  `min_idle` INT DEFAULT 5 COMMENT '最小空闲连接数',
  `max_lifetime` BIGINT DEFAULT 1800000 COMMENT '连接最大存活时间（毫秒）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_tenant_id` (`tenant_id`) COMMENT '租户ID唯一索引',
  KEY `idx_db_name` (`db_name`) COMMENT '数据库名称索引',
  KEY `idx_status` (`status`) COMMENT '状态索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='租户数据源配置表';
```

---

## 三、租户业务数据库 safety_tenant_{tenantId}

```sql
-- ================================================================
-- 创建租户业务数据库模板
-- 实际创建时 {tenantId} 替换为具体租户ID
-- ================================================================
CREATE DATABASE IF NOT EXISTS `safety_tenant_{tenantId}`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_general_ci;

USE `safety_tenant_{tenantId}`;
```

### 3.1 系统管理模块

#### 3.1.1 用户表

```sql
-- ================================
-- 表名：sys_user
-- 描述：用户表，存储系统用户基本信息
-- ================================
CREATE TABLE `sys_user` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `username` VARCHAR(50) NOT NULL COMMENT '用户名（登录账号）',
  `password` VARCHAR(200) NOT NULL COMMENT '密码（加密存储）',
  `real_name` VARCHAR(50) NOT NULL COMMENT '真实姓名',
  `nick_name` VARCHAR(50) DEFAULT NULL COMMENT '昵称',
  `avatar` VARCHAR(500) DEFAULT NULL COMMENT '头像地址',
  `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
  `phone` VARCHAR(20) NOT NULL COMMENT '手机号',
  `gender` TINYINT DEFAULT 0 COMMENT '性别（0-未知，1-男，2-女）',
  `organization_id` BIGINT DEFAULT NULL COMMENT '所属组织ID',
  `position` VARCHAR(100) DEFAULT NULL COMMENT '职位',
  `user_type` VARCHAR(20) NOT NULL DEFAULT 'NORMAL' COMMENT '用户类型（NORMAL-普通用户，ADMIN-管理员，SUPER_ADMIN-超级管理员）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `last_login_time` DATETIME DEFAULT NULL COMMENT '最后登录时间',
  `last_login_ip` VARCHAR(50) DEFAULT NULL COMMENT '最后登录IP',
  `login_fail_count` INT DEFAULT 0 COMMENT '连续登录失败次数',
  `lock_time` DATETIME DEFAULT NULL COMMENT '账号锁定时间',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username_tenant` (`username`, `tenant_id`) COMMENT '用户名+租户唯一索引',
  UNIQUE KEY `uk_phone_tenant` (`phone`, `tenant_id`) COMMENT '手机号+租户唯一索引',
  KEY `idx_organization_id` (`organization_id`) COMMENT '组织ID索引',
  KEY `idx_status` (`status`) COMMENT '状态索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引',
  KEY `idx_user_type` (`user_type`) COMMENT '用户类型索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户表';
```

#### 3.1.2 角色表

```sql
-- ================================
-- 表名：sys_role
-- 描述：角色表，定义系统角色及权限范围
-- ================================
CREATE TABLE `sys_role` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `role_name` VARCHAR(50) NOT NULL COMMENT '角色名称',
  `role_code` VARCHAR(50) NOT NULL COMMENT '角色编码（如：ADMIN，INSPECTOR）',
  `role_type` TINYINT DEFAULT 0 COMMENT '角色类型（0-系统角色，1-自定义角色）',
  `data_scope` TINYINT DEFAULT 1 COMMENT '数据权限范围（1-全部，2-本部门，3-本部门及以下，4-仅本人，5-自定义）',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_role_code_tenant` (`role_code`, `tenant_id`) COMMENT '角色编码+租户唯一索引',
  KEY `idx_status` (`status`) COMMENT '状态索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='角色表';
```

#### 3.1.3 用户角色关联表

```sql
-- ================================
-- 表名：sys_user_role
-- 描述：用户角色关联表，多对多关系
-- ================================
CREATE TABLE `sys_user_role` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `user_id` BIGINT NOT NULL COMMENT '用户ID',
  `role_id` BIGINT NOT NULL COMMENT '角色ID',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_role` (`user_id`, `role_id`) COMMENT '用户ID+角色ID唯一索引',
  KEY `idx_role_id` (`role_id`) COMMENT '角色ID索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户角色关联表';
```

#### 3.1.4 菜单权限表

```sql
-- ================================
-- 表名：sys_menu
-- 描述：菜单权限表，树形结构，定义系统菜单和权限按钮
-- ================================
CREATE TABLE `sys_menu` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `parent_id` BIGINT DEFAULT 0 COMMENT '父菜单ID（0表示顶级菜单）',
  `menu_name` VARCHAR(50) NOT NULL COMMENT '菜单名称',
  `menu_type` TINYINT NOT NULL COMMENT '菜单类型（1-目录，2-菜单，3-按钮）',
  `path` VARCHAR(200) DEFAULT NULL COMMENT '路由地址',
  `component` VARCHAR(200) DEFAULT NULL COMMENT '组件路径',
  `perms` VARCHAR(200) DEFAULT NULL COMMENT '权限标识（如：sys:user:add）',
  `icon` VARCHAR(100) DEFAULT NULL COMMENT '菜单图标',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `visible` TINYINT DEFAULT 1 COMMENT '是否可见（0-隐藏，1-可见）',
  `cache` TINYINT DEFAULT 0 COMMENT '是否缓存（0-不缓存，1-缓存）',
  `is_frame` TINYINT DEFAULT 0 COMMENT '是否外链（0-否，1-是）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_parent_id` (`parent_id`) COMMENT '父菜单ID索引',
  KEY `idx_status` (`status`) COMMENT '状态索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引',
  KEY `idx_menu_type` (`menu_type`) COMMENT '菜单类型索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='菜单权限表';
```

#### 3.1.5 角色菜单关联表

```sql
-- ================================
-- 表名：sys_role_menu
-- 描述：角色菜单关联表，多对多关系，定义角色拥有的菜单权限
-- ================================
CREATE TABLE `sys_role_menu` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `role_id` BIGINT NOT NULL COMMENT '角色ID',
  `menu_id` BIGINT NOT NULL COMMENT '菜单ID',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_role_menu` (`role_id`, `menu_id`) COMMENT '角色ID+菜单ID唯一索引',
  KEY `idx_menu_id` (`menu_id`) COMMENT '菜单ID索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='角色菜单关联表';
```

#### 3.1.6 组织架构表

```sql
-- ================================
-- 表名：sys_organization
-- 描述：组织架构表，树形结构，支持多级部门/单位
-- ================================
CREATE TABLE `sys_organization` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `parent_id` BIGINT DEFAULT 0 COMMENT '父组织ID（0表示顶级组织）',
  `org_name` VARCHAR(100) NOT NULL COMMENT '组织名称',
  `org_code` VARCHAR(50) NOT NULL COMMENT '组织编码',
  `org_type` TINYINT DEFAULT 1 COMMENT '组织类型（1-公司，2-部门，3-班组，4-岗位）',
  `leader` VARCHAR(50) DEFAULT NULL COMMENT '负责人姓名',
  `leader_phone` VARCHAR(20) DEFAULT NULL COMMENT '负责人电话',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_org_code_tenant` (`org_code`, `tenant_id`) COMMENT '组织编码+租户唯一索引',
  KEY `idx_parent_id` (`parent_id`) COMMENT '父组织ID索引',
  KEY `idx_status` (`status`) COMMENT '状态索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引',
  KEY `idx_org_type` (`org_type`) COMMENT '组织类型索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='组织架构表';
```

#### 3.1.7 数据字典表

```sql
-- ================================
-- 表名：sys_dict
-- 描述：数据字典表，定义字典类型
-- ================================
CREATE TABLE `sys_dict` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `dict_name` VARCHAR(100) NOT NULL COMMENT '字典名称',
  `dict_type` VARCHAR(100) NOT NULL COMMENT '字典类型（唯一标识，如：sys_user_sex）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_dict_type_tenant` (`dict_type`, `tenant_id`) COMMENT '字典类型+租户唯一索引',
  KEY `idx_status` (`status`) COMMENT '状态索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='数据字典表';
```

#### 3.1.8 数据字典项表

```sql
-- ================================
-- 表名：sys_dict_item
-- 描述：数据字典项表，定义字典类型下的具体选项值
-- ================================
CREATE TABLE `sys_dict_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `dict_id` BIGINT NOT NULL COMMENT '字典ID',
  `dict_type` VARCHAR(100) NOT NULL COMMENT '字典类型（冗余字段，方便查询）',
  `item_label` VARCHAR(100) NOT NULL COMMENT '字典标签（显示值）',
  `item_value` VARCHAR(100) NOT NULL COMMENT '字典值（存储值）',
  `item_color` VARCHAR(30) DEFAULT NULL COMMENT '标签颜色（前端展示用）',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_dict_id` (`dict_id`) COMMENT '字典ID索引',
  KEY `idx_dict_type` (`dict_type`) COMMENT '字典类型索引',
  KEY `idx_status` (`status`) COMMENT '状态索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='数据字典项表';
```

#### 3.1.9 系统配置表

```sql
-- ================================
-- 表名：sys_config
-- 描述：系统配置表，存储功能开关、系统参数等键值对配置
-- ================================
CREATE TABLE `sys_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `config_name` VARCHAR(100) NOT NULL COMMENT '配置名称',
  `config_key` VARCHAR(100) NOT NULL COMMENT '配置键（唯一标识）',
  `config_value` VARCHAR(2000) NOT NULL COMMENT '配置值',
  `config_type` VARCHAR(20) DEFAULT 'STRING' COMMENT '值类型（STRING-字符串，NUMBER-数字，BOOLEAN-布尔，JSON-JSON对象）',
  `config_group` VARCHAR(50) DEFAULT 'DEFAULT' COMMENT '配置分组（如：SYSTEM-系统配置，BUSINESS-业务配置，NOTIFY-通知配置）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注说明',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_config_key_tenant` (`config_key`, `tenant_id`) COMMENT '配置键+租户唯一索引',
  KEY `idx_config_group` (`config_group`) COMMENT '配置分组索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统配置表';
```

---

### 3.2 项目管理模块

#### 3.2.1 项目表

```sql
-- ================================
-- 表名：biz_project
-- 描述：项目表，存储工程项目基本信息
-- ================================
CREATE TABLE `biz_project` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `project_name` VARCHAR(200) NOT NULL COMMENT '项目名称',
  `project_code` VARCHAR(50) NOT NULL COMMENT '项目编号',
  `project_type` VARCHAR(30) DEFAULT NULL COMMENT '项目类型（如：HOUSEBUILD-房建，MUNICIPAL-市政，TRANSPORT-交通）',
  `construction_scale` VARCHAR(500) DEFAULT NULL COMMENT '建设规模',
  `total_investment` DECIMAL(18,2) DEFAULT NULL COMMENT '总投资额（万元）',
  `plan_start_date` DATE DEFAULT NULL COMMENT '计划开工日期',
  `plan_end_date` DATE DEFAULT NULL COMMENT '计划竣工日期',
  `actual_start_date` DATE DEFAULT NULL COMMENT '实际开工日期',
  `actual_end_date` DATE DEFAULT NULL COMMENT '实际竣工日期',
  `project_status` TINYINT DEFAULT 1 COMMENT '项目状态（0-筹备中，1-在建，2-已竣工，3-停工，4-已终止）',
  `address` VARCHAR(500) DEFAULT NULL COMMENT '项目地址',
  `longitude` DECIMAL(10,6) DEFAULT NULL COMMENT '经度',
  `latitude` DECIMAL(10,6) DEFAULT NULL COMMENT '纬度',
  `description` TEXT DEFAULT NULL COMMENT '项目描述',
  `cover_image` VARCHAR(500) DEFAULT NULL COMMENT '项目封面图',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_project_code_tenant` (`project_code`, `tenant_id`) COMMENT '项目编号+租户唯一索引',
  KEY `idx_project_name` (`project_name`) COMMENT '项目名称索引',
  KEY `idx_project_status` (`project_status`) COMMENT '项目状态索引',
  KEY `idx_status_create_time` (`status`, `create_time`) COMMENT '状态+创建时间组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='项目表';
```

#### 3.2.2 项目关联单位表

```sql
-- ================================
-- 表名：biz_project_unit
-- 描述：项目关联单位表，记录项目涉及的施工/监理/建设/设计等单位
-- ================================
CREATE TABLE `biz_project_unit` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `project_id` BIGINT NOT NULL COMMENT '项目ID',
  `unit_type` VARCHAR(30) NOT NULL COMMENT '单位类型（CONSTRUCTION-施工单位，SUPERVISION-监理单位，BUILDER-建设单位，DESIGN-设计单位）',
  `unit_name` VARCHAR(200) NOT NULL COMMENT '单位名称',
  `unified_social_credit_code` VARCHAR(50) DEFAULT NULL COMMENT '统一社会信用代码',
  `legal_person` VARCHAR(50) DEFAULT NULL COMMENT '法人代表',
  `contact_person` VARCHAR(50) DEFAULT NULL COMMENT '联系人',
  `contact_phone` VARCHAR(20) DEFAULT NULL COMMENT '联系电话',
  `address` VARCHAR(500) DEFAULT NULL COMMENT '单位地址',
  `qualification_level` VARCHAR(100) DEFAULT NULL COMMENT '资质等级',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_project_id` (`project_id`) COMMENT '项目ID索引',
  KEY `idx_unit_type` (`unit_type`) COMMENT '单位类型索引',
  KEY `idx_project_unit` (`project_id`, `unit_type`) COMMENT '项目ID+单位类型组合索引',
  KEY `idx_status` (`status`) COMMENT '状态索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='项目关联单位表';
```

#### 3.2.3 项目成员表

```sql
-- ================================
-- 表名：biz_project_member
-- 描述：项目成员表，记录参与项目的人员信息及其角色
-- ================================
CREATE TABLE `biz_project_member` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `project_id` BIGINT NOT NULL COMMENT '项目ID',
  `user_id` BIGINT NOT NULL COMMENT '用户ID',
  `unit_id` BIGINT DEFAULT NULL COMMENT '所属单位ID（关联biz_project_unit）',
  `member_role` VARCHAR(30) NOT NULL COMMENT '项目角色（PROJECT_MANAGER-项目经理，SAFETY_OFFICER-安全员，SUPERVISOR-监理工程师，INSPECTOR-巡查员等）',
  `duty` VARCHAR(200) DEFAULT NULL COMMENT '职责描述',
  `join_date` DATE DEFAULT NULL COMMENT '加入日期',
  `leave_date` DATE DEFAULT NULL COMMENT '离开日期',
  `is_primary` TINYINT DEFAULT 0 COMMENT '是否主要负责人（0-否，1-是）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_project_id` (`project_id`) COMMENT '项目ID索引',
  KEY `idx_user_id` (`user_id`) COMMENT '用户ID索引',
  KEY `idx_unit_id` (`unit_id`) COMMENT '单位ID索引',
  KEY `idx_member_role` (`member_role`) COMMENT '项目角色索引',
  KEY `idx_project_user` (`project_id`, `user_id`) COMMENT '项目ID+用户ID组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='项目成员表';
```

---

### 3.3 巡查体系模块（核心）

#### 3.3.1 巡查体系表

```sql
-- ================================
-- 表名：biz_inspect_system
-- 描述：巡查体系表，一套体系的总配置，定义巡查体系的名称、适用范围、版本等
-- ================================
CREATE TABLE `biz_inspect_system` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `system_name` VARCHAR(200) NOT NULL COMMENT '体系名称',
  `system_code` VARCHAR(50) NOT NULL COMMENT '体系编码',
  `version` VARCHAR(20) DEFAULT '1.0' COMMENT '版本号',
  `description` TEXT DEFAULT NULL COMMENT '体系描述',
  `applicable_scope` VARCHAR(500) DEFAULT NULL COMMENT '适用范围（如：房建工程、市政工程）',
  `framework_type` VARCHAR(30) DEFAULT NULL COMMENT '默认评分框架类型（CONSTRUCTION-施工单位，SUPERVISION-监理单位）',
  `is_default` TINYINT DEFAULT 0 COMMENT '是否默认体系（0-否，1-是）',
  `publish_status` TINYINT DEFAULT 0 COMMENT '发布状态（0-草稿，1-已发布，2-已归档）',
  `publish_time` DATETIME DEFAULT NULL COMMENT '发布时间',
  `publish_by` BIGINT DEFAULT NULL COMMENT '发布人ID',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_system_code_tenant` (`system_code`, `tenant_id`) COMMENT '体系编码+租户唯一索引',
  KEY `idx_system_name` (`system_name`) COMMENT '体系名称索引',
  KEY `idx_publish_status` (`publish_status`) COMMENT '发布状态索引',
  KEY `idx_status_create_time` (`status`, `create_time`) COMMENT '状态+创建时间组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='巡查体系表';
```

#### 3.3.2 检查分类表

```sql
-- ================================
-- 表名：biz_check_category
-- 描述：检查分类表，一级分类，如"现场安全-脚手架工程"、"安全管理-安全教育培训"
-- ================================
CREATE TABLE `biz_check_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `system_id` BIGINT NOT NULL COMMENT '所属巡查体系ID',
  `category_name` VARCHAR(100) NOT NULL COMMENT '分类名称',
  `category_code` VARCHAR(50) NOT NULL COMMENT '分类编码',
  `module_code` VARCHAR(50) DEFAULT NULL COMMENT '所属评分模块编码（SITE_SAFETY-现场安全，CONSTRUCTION_MGMT-施工管理，BUILDER_MGMT-建设管理，SUPERVISION_MGMT-监理管理）',
  `icon` VARCHAR(100) DEFAULT NULL COMMENT '分类图标',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `description` VARCHAR(500) DEFAULT NULL COMMENT '分类描述',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_system_id` (`system_id`) COMMENT '巡查体系ID索引',
  KEY `idx_category_code` (`category_code`) COMMENT '分类编码索引',
  KEY `idx_module_code` (`module_code`) COMMENT '评分模块编码索引',
  KEY `idx_system_category` (`system_id`, `category_code`) COMMENT '体系ID+分类编码组合索引',
  KEY `idx_status_sort` (`status`, `sort_order`) COMMENT '状态+排序组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='检查分类表';
```

#### 3.3.3 检查项表

```sql
-- ================================
-- 表名：biz_check_item
-- 描述：检查项表，二级子项+三级检查点，parent_id自关联树形结构
--       二级子项：parent_id指向check_category的id
--       三级检查点：parent_id指向二级子项的id
-- ================================
CREATE TABLE `biz_check_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `category_id` BIGINT NOT NULL COMMENT '所属检查分类ID',
  `parent_id` BIGINT DEFAULT 0 COMMENT '父检查项ID（0表示二级子项，非0表示三级检查点）',
  `item_name` VARCHAR(200) NOT NULL COMMENT '检查项名称',
  `item_code` VARCHAR(50) NOT NULL COMMENT '检查项编码',
  `item_level` TINYINT NOT NULL DEFAULT 2 COMMENT '层级（2-二级子项，3-三级检查点）',
  `check_content` TEXT DEFAULT NULL COMMENT '检查内容描述',
  `check_standard` TEXT DEFAULT NULL COMMENT '检查标准/依据',
  `score_value` DECIMAL(6,2) DEFAULT NULL COMMENT '应得分值（三级检查点使用）',
  `is_required` TINYINT DEFAULT 1 COMMENT '是否必检项（0-否，1-是）',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_category_id` (`category_id`) COMMENT '检查分类ID索引',
  KEY `idx_parent_id` (`parent_id`) COMMENT '父检查项ID索引',
  KEY `idx_item_code` (`item_code`) COMMENT '检查项编码索引',
  KEY `idx_item_level` (`item_level`) COMMENT '层级索引',
  KEY `idx_category_parent` (`category_id`, `parent_id`) COMMENT '分类ID+父ID组合索引',
  KEY `idx_status_sort` (`status`, `sort_order`) COMMENT '状态+排序组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='检查项表';
```

#### 3.3.4 问题模板表

```sql
-- ================================
-- 表名：biz_problem_template
-- 描述：问题模板表，挂在三级检查点下，APP端巡查时选择问题可自动带入描述和建议
-- ================================
CREATE TABLE `biz_problem_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `check_item_id` BIGINT NOT NULL COMMENT '关联的三级检查点ID',
  `title` VARCHAR(200) NOT NULL COMMENT '问题标题（简短描述）',
  `description` TEXT NOT NULL COMMENT '问题描述（详细，APP端自动带入）',
  `hazard_level` VARCHAR(10) NOT NULL COMMENT '隐患等级（I-一级（重大），II-二级（严重），III-三级（一般），IV-四级（轻微））',
  `deduct_score` DECIMAL(6,2) NOT NULL DEFAULT 0.00 COMMENT '扣分值',
  `rectify_suggestion` TEXT DEFAULT NULL COMMENT '整改建议（APP端自动带入）',
  `rectify_days` INT DEFAULT NULL COMMENT '建议整改天数',
  `regulation_clause` VARCHAR(500) DEFAULT NULL COMMENT '规范条文（如：《建筑施工安全检查标准》JGJ59-2011 第3.x.x条）',
  `primary_responsible` VARCHAR(30) DEFAULT NULL COMMENT '主责角色（CONSTRUCTION-施工单位，SUPERVISION-监理单位，BUILDER-建设单位，DESIGN-设计单位）',
  `secondary_responsible` VARCHAR(30) DEFAULT NULL COMMENT '辅责角色',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `usage_count` INT DEFAULT 0 COMMENT '使用次数（统计用）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_check_item_id` (`check_item_id`) COMMENT '三级检查点ID索引',
  KEY `idx_hazard_level` (`hazard_level`) COMMENT '隐患等级索引',
  KEY `idx_primary_responsible` (`primary_responsible`) COMMENT '主责角色索引',
  KEY `idx_status_sort` (`status`, `sort_order`) COMMENT '状态+排序组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='问题模板表';
```

#### 3.3.5 评分权重配置表

```sql
-- ================================
-- 表名：biz_score_weight_config
-- 描述：评分权重配置表，支持双轨评分框架
--       施工单位框架：现场安全70% + 施工管理10% + 建设管理10% + 监理管理10%
--       监理单位框架：现场安全70% + 建设管理15% + 监理管理15%
-- ================================
CREATE TABLE `biz_score_weight_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `system_id` BIGINT NOT NULL COMMENT '所属巡查体系ID',
  `framework_type` VARCHAR(30) NOT NULL COMMENT '评分框架类型（CONSTRUCTION-施工单位，SUPERVISION-监理单位）',
  `module_code` VARCHAR(50) NOT NULL COMMENT '模块编码（SITE_SAFETY-现场安全，CONSTRUCTION_MGMT-施工管理，BUILDER_MGMT-建设管理，SUPERVISION_MGMT-监理管理）',
  `module_name` VARCHAR(100) NOT NULL COMMENT '模块名称',
  `weight` DECIMAL(5,2) NOT NULL COMMENT '权重百分比（如：70.00表示70%）',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_system_id` (`system_id`) COMMENT '巡查体系ID索引',
  KEY `idx_framework_type` (`framework_type`) COMMENT '评分框架类型索引',
  KEY `idx_module_code` (`module_code`) COMMENT '模块编码索引',
  KEY `idx_system_framework` (`system_id`, `framework_type`) COMMENT '体系ID+框架类型组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='评分权重配置表';
```

#### 3.3.6 评分规则表

```sql
-- ================================
-- 表名：biz_score_rule
-- 描述：评分规则表，定义满分值、合格标准、等级划分等评分规则
-- ================================
CREATE TABLE `biz_score_rule` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `system_id` BIGINT NOT NULL COMMENT '所属巡查体系ID',
  `rule_name` VARCHAR(100) NOT NULL COMMENT '规则名称',
  `framework_type` VARCHAR(30) NOT NULL COMMENT '评分框架类型（CONSTRUCTION-施工单位，SUPERVISION-监理单位）',
  `full_score` DECIMAL(6,2) NOT NULL DEFAULT 100.00 COMMENT '满分值',
  `pass_score` DECIMAL(6,2) NOT NULL DEFAULT 70.00 COMMENT '合格分数线',
  `excellent_score` DECIMAL(6,2) NOT NULL DEFAULT 85.00 COMMENT '优秀分数线',
  `grade_a_min` DECIMAL(6,2) DEFAULT 90.00 COMMENT 'A级（优秀）最低分',
  `grade_b_min` DECIMAL(6,2) DEFAULT 80.00 COMMENT 'B级（良好）最低分',
  `grade_c_min` DECIMAL(6,2) DEFAULT 70.00 COMMENT 'C级（合格）最低分',
  `grade_d_min` DECIMAL(6,2) DEFAULT 60.00 COMMENT 'D级（不合格）最低分',
  `skip_item_handling` VARCHAR(30) DEFAULT 'EXCLUDE' COMMENT '甩项处理方式（EXCLUDE-从满分中扣除，AVERAGE-按比例折算）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_system_id` (`system_id`) COMMENT '巡查体系ID索引',
  KEY `idx_framework_type` (`framework_type`) COMMENT '评分框架类型索引',
  KEY `idx_system_framework` (`system_id`, `framework_type`) COMMENT '体系ID+框架类型组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='评分规则表';
```

#### 3.3.7 正负面清单表

```sql
-- ================================
-- 表名：biz_checklist
-- 描述：正负面清单表，记录安全管理的正面行为（加分项）和负面行为（扣分项）清单
-- ================================
CREATE TABLE `biz_checklist` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `system_id` BIGINT NOT NULL COMMENT '所属巡查体系ID',
  `list_type` VARCHAR(20) NOT NULL COMMENT '清单类型（POSITIVE-正面清单，NEGATIVE-负面清单）',
  `category_id` BIGINT DEFAULT NULL COMMENT '关联检查分类ID',
  `item_title` VARCHAR(200) NOT NULL COMMENT '清单项标题',
  `item_content` TEXT NOT NULL COMMENT '清单项内容',
  `score_impact` DECIMAL(6,2) DEFAULT NULL COMMENT '分值影响（正面为加分，负面为扣分）',
  `regulation_clause` VARCHAR(500) DEFAULT NULL COMMENT '依据规范条文',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_system_id` (`system_id`) COMMENT '巡查体系ID索引',
  KEY `idx_list_type` (`list_type`) COMMENT '清单类型索引',
  KEY `idx_category_id` (`category_id`) COMMENT '检查分类ID索引',
  KEY `idx_system_list_type` (`system_id`, `list_type`) COMMENT '体系ID+清单类型组合索引',
  KEY `idx_status_sort` (`status`, `sort_order`) COMMENT '状态+排序组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='正负面清单表';
```

#### 3.3.8 危大工程配置表

```sql
-- ================================
-- 表名：biz_danger_project_config
-- 描述：危大工程配置表，定义危险性较大的分部分项工程类型及管理要求
-- ================================
CREATE TABLE `biz_danger_project_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `system_id` BIGINT NOT NULL COMMENT '所属巡查体系ID',
  `danger_type` VARCHAR(50) NOT NULL COMMENT '危大工程类型编码',
  `danger_name` VARCHAR(200) NOT NULL COMMENT '危大工程名称',
  `danger_level` VARCHAR(20) NOT NULL COMMENT '危险等级（MAJOR-超过一定规模的危大工程，GENERAL-一般危大工程）',
  `description` TEXT DEFAULT NULL COMMENT '工程描述',
  `check_focus` TEXT DEFAULT NULL COMMENT '检查重点（JSON数组，存储检查要点）',
  `safety_requirements` TEXT DEFAULT NULL COMMENT '安全管理要求',
  `regulation_basis` VARCHAR(500) DEFAULT NULL COMMENT '法规依据',
  `need_special_plan` TINYINT DEFAULT 1 COMMENT '是否需要专项施工方案（0-否，1-是）',
  `need_expert_review` TINYINT DEFAULT 0 COMMENT '是否需要专家论证（0-否，1-是）',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_system_id` (`system_id`) COMMENT '巡查体系ID索引',
  KEY `idx_danger_type` (`danger_type`) COMMENT '危大工程类型索引',
  KEY `idx_danger_level` (`danger_level`) COMMENT '危险等级索引',
  KEY `idx_status_sort` (`status`, `sort_order`) COMMENT '状态+排序组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='危大工程配置表';
```

---

### 3.4 诊治计划模块

#### 3.4.1 巡查计划表

```sql
-- ================================
-- 表名：biz_inspect_plan
-- 描述：巡查计划表，定义巡查的时间、范围、体系、人员等计划信息
-- ================================
CREATE TABLE `biz_inspect_plan` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `plan_name` VARCHAR(200) NOT NULL COMMENT '计划名称',
  `plan_code` VARCHAR(50) DEFAULT NULL COMMENT '计划编号',
  `project_id` BIGINT NOT NULL COMMENT '项目ID',
  `system_id` BIGINT NOT NULL COMMENT '巡查体系ID',
  `framework_type` VARCHAR(30) NOT NULL COMMENT '评分框架类型（CONSTRUCTION-施工单位，SUPERVISION-监理单位）',
  `plan_type` VARCHAR(20) DEFAULT 'REGULAR' COMMENT '计划类型（REGULAR-定期巡查，SPECIAL-专项巡查，FOLLOW_UP-跟踪复查，RANDOM-随机抽查）',
  `plan_start_time` DATETIME NOT NULL COMMENT '计划开始时间',
  `plan_end_time` DATETIME NOT NULL COMMENT '计划结束时间',
  `inspect_date` DATE DEFAULT NULL COMMENT '实际巡查日期',
  `inspect_location` VARCHAR(500) DEFAULT NULL COMMENT '巡查地点',
  `inspect_content` TEXT DEFAULT NULL COMMENT '巡查内容说明',
  `plan_status` TINYINT DEFAULT 0 COMMENT '计划状态（0-待执行，1-进行中，2-已完成，3-已取消，4-已逾期）',
  `actual_start_time` DATETIME DEFAULT NULL COMMENT '实际开始时间',
  `actual_end_time` DATETIME DEFAULT NULL COMMENT '实际结束时间',
  `report_id` BIGINT DEFAULT NULL COMMENT '关联的报告ID（完成后生成）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_project_id` (`project_id`) COMMENT '项目ID索引',
  KEY `idx_system_id` (`system_id`) COMMENT '巡查体系ID索引',
  KEY `idx_plan_status` (`plan_status`) COMMENT '计划状态索引',
  KEY `idx_framework_type` (`framework_type`) COMMENT '评分框架类型索引',
  KEY `idx_plan_type` (`plan_type`) COMMENT '计划类型索引',
  KEY `idx_project_status` (`project_id`, `plan_status`) COMMENT '项目ID+计划状态组合索引',
  KEY `idx_plan_time` (`plan_start_time`, `plan_end_time`) COMMENT '计划时间范围索引',
  KEY `idx_status_create_time` (`status`, `create_time`) COMMENT '状态+创建时间组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='巡查计划表';
```

#### 3.4.2 计划巡查人员分配表

```sql
-- ================================
-- 表名：biz_plan_assignee
-- 描述：计划巡查人员分配表，记录每个巡查计划分配的巡查人员
-- ================================
CREATE TABLE `biz_plan_assignee` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `plan_id` BIGINT NOT NULL COMMENT '巡查计划ID',
  `user_id` BIGINT NOT NULL COMMENT '用户ID',
  `assignee_role` VARCHAR(30) DEFAULT 'INSPECTOR' COMMENT '分配角色（LEADER-组长，INSPECTOR-巡查员，RECORDER-记录员，OBSERVER-观察员）',
  `assign_time` DATETIME DEFAULT NULL COMMENT '分配时间',
  `confirm_status` TINYINT DEFAULT 0 COMMENT '确认状态（0-待确认，1-已确认，2-已拒绝）',
  `confirm_time` DATETIME DEFAULT NULL COMMENT '确认时间',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_plan_id` (`plan_id`) COMMENT '巡查计划ID索引',
  KEY `idx_user_id` (`user_id`) COMMENT '用户ID索引',
  KEY `idx_assignee_role` (`assignee_role`) COMMENT '分配角色索引',
  KEY `idx_confirm_status` (`confirm_status`) COMMENT '确认状态索引',
  KEY `idx_plan_user` (`plan_id`, `user_id`) COMMENT '计划ID+用户ID组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='计划巡查人员分配表';
```

---

### 3.5 诊治报告模块

#### 3.5.1 诊治报告主表

```sql
-- ================================
-- 表名：biz_diagnosis_report
-- 描述：诊治报告主表，每次巡查完成后生成的综合报告
-- ================================
CREATE TABLE `biz_diagnosis_report` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `report_no` VARCHAR(50) NOT NULL COMMENT '报告编号（如：RPT-2024-0001）',
  `report_title` VARCHAR(300) NOT NULL COMMENT '报告标题',
  `project_id` BIGINT NOT NULL COMMENT '项目ID',
  `plan_id` BIGINT DEFAULT NULL COMMENT '关联巡查计划ID',
  `system_id` BIGINT NOT NULL COMMENT '巡查体系ID',
  `framework_type` VARCHAR(30) NOT NULL COMMENT '评分框架类型（CONSTRUCTION-施工单位，SUPERVISION-监理单位）',
  `inspect_date` DATE NOT NULL COMMENT '巡查日期',
  `inspect_team` VARCHAR(500) DEFAULT NULL COMMENT '巡查组成员（JSON数组）',
  `inspect_location` VARCHAR(500) DEFAULT NULL COMMENT '巡查地点',
  `weather_condition` VARCHAR(50) DEFAULT NULL COMMENT '天气情况',
  `construction_stage` VARCHAR(100) DEFAULT NULL COMMENT '施工阶段',
  `total_score` DECIMAL(6,2) DEFAULT NULL COMMENT '综合得分',
  `total_full_score` DECIMAL(6,2) DEFAULT NULL COMMENT '综合满分（去掉甩项后）',
  `grade` VARCHAR(5) DEFAULT NULL COMMENT '综合等级（A/B/C/D）',
  `problem_count` INT DEFAULT 0 COMMENT '问题总数',
  `hazard_count` INT DEFAULT 0 COMMENT '隐患总数',
  `skipped_count` INT DEFAULT 0 COMMENT '甩项总数',
  `overall_opinion` TEXT DEFAULT NULL COMMENT '总体评价意见',
  `report_status` TINYINT DEFAULT 0 COMMENT '报告状态（0-草稿，1-待审核，2-已审核，3-已发布，4-已退回）',
  `publish_time` DATETIME DEFAULT NULL COMMENT '发布时间',
  `publish_by` BIGINT DEFAULT NULL COMMENT '发布人ID',
  `review_by` BIGINT DEFAULT NULL COMMENT '审核人ID',
  `review_time` DATETIME DEFAULT NULL COMMENT '审核时间',
  `review_opinion` VARCHAR(500) DEFAULT NULL COMMENT '审核意见',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_report_no_tenant` (`report_no`, `tenant_id`) COMMENT '报告编号+租户唯一索引',
  KEY `idx_project_id` (`project_id`) COMMENT '项目ID索引',
  KEY `idx_plan_id` (`plan_id`) COMMENT '巡查计划ID索引',
  KEY `idx_system_id` (`system_id`) COMMENT '巡查体系ID索引',
  KEY `idx_framework_type` (`framework_type`) COMMENT '评分框架类型索引',
  KEY `idx_inspect_date` (`inspect_date`) COMMENT '巡查日期索引',
  KEY `idx_report_status` (`report_status`) COMMENT '报告状态索引',
  KEY `idx_project_date` (`project_id`, `inspect_date`) COMMENT '项目ID+巡查日期组合索引',
  KEY `idx_status_create_time` (`status`, `create_time`) COMMENT '状态+创建时间组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='诊治报告主表';
```

#### 3.5.2 报告检查结果明细表

```sql
-- ================================
-- 表名：biz_report_check_result
-- 描述：报告检查结果明细表，记录每个检查项的检查状态、扣分、得分等详细信息
-- ================================
CREATE TABLE `biz_report_check_result` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `report_id` BIGINT NOT NULL COMMENT '关联报告ID',
  `check_item_id` BIGINT NOT NULL COMMENT '关联检查项ID',
  `category_id` BIGINT DEFAULT NULL COMMENT '关联检查分类ID（冗余字段，方便查询）',
  `check_status` VARCHAR(20) NOT NULL DEFAULT 'NORMAL' COMMENT '检查状态（NORMAL-正常，PROBLEM-有问题，SKIPPED-甩项）',
  `problem_template_id` BIGINT DEFAULT NULL COMMENT '关联的问题模板ID（有问题时选择）',
  `full_score` DECIMAL(6,2) DEFAULT NULL COMMENT '应得分值',
  `deduct_score` DECIMAL(6,2) DEFAULT 0.00 COMMENT '扣分值（从模板自动带入或手动填写）',
  `actual_score` DECIMAL(6,2) DEFAULT NULL COMMENT '实际得分（应得分-扣分）',
  `images` JSON DEFAULT NULL COMMENT '现场照片（JSON数组，存储文件ID列表）',
  `remark` VARCHAR(1000) DEFAULT NULL COMMENT '备注',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_report_id` (`report_id`) COMMENT '报告ID索引',
  KEY `idx_check_item_id` (`check_item_id`) COMMENT '检查项ID索引',
  KEY `idx_category_id` (`category_id`) COMMENT '检查分类ID索引',
  KEY `idx_problem_template_id` (`problem_template_id`) COMMENT '问题模板ID索引',
  KEY `idx_check_status` (`check_status`) COMMENT '检查状态索引',
  KEY `idx_report_category` (`report_id`, `category_id`) COMMENT '报告ID+分类ID组合索引',
  KEY `idx_report_status` (`report_id`, `check_status`) COMMENT '报告ID+检查状态组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='报告检查结果明细表';
```

#### 3.5.3 报告评分表

```sql
-- ================================
-- 表名：biz_report_score
-- 描述：报告评分表，支持双轨评分，记录各模块的得分率和加权得分
-- ================================
CREATE TABLE `biz_report_score` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `report_id` BIGINT NOT NULL COMMENT '关联报告ID',
  `framework_type` VARCHAR(30) NOT NULL COMMENT '评分框架类型（CONSTRUCTION-施工单位，SUPERVISION-监理单位）',
  `module_code` VARCHAR(50) NOT NULL COMMENT '模块编码（SITE_SAFETY-现场安全，CONSTRUCTION_MGMT-施工管理，BUILDER_MGMT-建设管理，SUPERVISION_MGMT-监理管理）',
  `module_name` VARCHAR(100) NOT NULL COMMENT '模块名称',
  `weight` DECIMAL(5,2) NOT NULL COMMENT '权重百分比（如：70.00表示70%）',
  `total_full_score` DECIMAL(8,2) DEFAULT NULL COMMENT '模块满分（所有检查项满分之和）',
  `total_effective_score` DECIMAL(8,2) DEFAULT NULL COMMENT '有效满分（去掉甩项后的满分）',
  `total_actual_score` DECIMAL(8,2) DEFAULT NULL COMMENT '实际得分（去掉甩项后的实际得分）',
  `raw_score` DECIMAL(5,2) DEFAULT NULL COMMENT '原始得分率（实际得分/有效满分*100）',
  `weighted_score` DECIMAL(6,2) DEFAULT NULL COMMENT '加权得分（原始得分率*权重/100）',
  `skipped_score` DECIMAL(8,2) DEFAULT NULL COMMENT '甩项分值（被甩掉的检查项满分之和）',
  `skipped_count` INT DEFAULT 0 COMMENT '甩项数量',
  `problem_count` INT DEFAULT 0 COMMENT '问题数量',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_report_id` (`report_id`) COMMENT '报告ID索引',
  KEY `idx_framework_type` (`framework_type`) COMMENT '评分框架类型索引',
  KEY `idx_module_code` (`module_code`) COMMENT '模块编码索引',
  KEY `idx_report_framework` (`report_id`, `framework_type`) COMMENT '报告ID+框架类型组合索引',
  KEY `idx_report_module` (`report_id`, `module_code`) COMMENT '报告ID+模块编码组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='报告评分表';
```

#### 3.5.4 报告Tab数据表

```sql
-- ================================
-- 表名：biz_report_tab_data
-- 描述：报告Tab数据表，存储报告各Tab页的JSON数据（11个Tab的详细数据）
-- ================================
CREATE TABLE `biz_report_tab_data` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `report_id` BIGINT NOT NULL COMMENT '关联报告ID',
  `tab_code` VARCHAR(50) NOT NULL COMMENT 'Tab编码（如：OVERVIEW-总览，SITE_SAFETY-现场安全，CONSTRUCTION_MGMT-施工管理，BUILDER_MGMT-建设管理，SUPERVISION_MGMT-监理管理，HAZARD_SUMMARY-隐患汇总，SCORE_DETAIL-评分详情，IMPROVE_SUGGESTION-改进建议，CHECKLIST-正负面清单，DANGER_PROJECT-危大工程，ATTACHMENT-附件）',
  `tab_name` VARCHAR(100) NOT NULL COMMENT 'Tab名称',
  `tab_data` JSON DEFAULT NULL COMMENT 'Tab数据（JSON格式，存储该Tab的完整展示数据）',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_report_id` (`report_id`) COMMENT '报告ID索引',
  KEY `idx_tab_code` (`tab_code`) COMMENT 'Tab编码索引',
  UNIQUE KEY `uk_report_tab` (`report_id`, `tab_code`) COMMENT '报告ID+Tab编码唯一索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='报告Tab数据表';
```

---

### 3.6 隐患整改模块

#### 3.6.1 隐患表

```sql
-- ================================
-- 表名：biz_hazard
-- 描述：隐患表，记录巡查中发现的安全隐患信息及整改跟踪
-- ================================
CREATE TABLE `biz_hazard` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `hazard_no` VARCHAR(50) NOT NULL COMMENT '隐患编号（如：HZ-2024-0001）',
  `hazard_title` VARCHAR(300) NOT NULL COMMENT '隐患标题',
  `hazard_description` TEXT NOT NULL COMMENT '隐患描述',
  `hazard_level` VARCHAR(10) NOT NULL COMMENT '隐患等级（I-一级（重大），II-二级（严重），III-三级（一般），IV-四级（轻微））',
  `report_id` BIGINT DEFAULT NULL COMMENT '来源报告ID',
  `check_result_id` BIGINT DEFAULT NULL COMMENT '来源检查结果明细ID',
  `project_id` BIGINT NOT NULL COMMENT '项目ID',
  `check_category_id` BIGINT DEFAULT NULL COMMENT '检查分类ID',
  `check_item_id` BIGINT DEFAULT NULL COMMENT '检查项ID',
  `location` VARCHAR(500) DEFAULT NULL COMMENT '隐患位置',
  `images` JSON DEFAULT NULL COMMENT '隐患图片（JSON数组，存储文件ID列表）',
  `rectify_requirement` TEXT DEFAULT NULL COMMENT '整改要求',
  `rectify_suggestion` TEXT DEFAULT NULL COMMENT '整改建议',
  `rectify_deadline` DATETIME DEFAULT NULL COMMENT '整改期限',
  `primary_responsible_id` BIGINT DEFAULT NULL COMMENT '主责人ID',
  `primary_responsible_unit_id` BIGINT DEFAULT NULL COMMENT '主责单位ID',
  `primary_responsible_role` VARCHAR(30) DEFAULT NULL COMMENT '主责角色',
  `secondary_responsible_id` BIGINT DEFAULT NULL COMMENT '辅责人ID',
  `secondary_responsible_unit_id` BIGINT DEFAULT NULL COMMENT '辅责单位ID',
  `secondary_responsible_role` VARCHAR(30) DEFAULT NULL COMMENT '辅责角色',
  `hazard_status` TINYINT DEFAULT 0 COMMENT '隐患状态（0-待整改，1-整改中，2-待复查，3-已整改，4-已关闭，5-已逾期）',
  `rectify_time` DATETIME DEFAULT NULL COMMENT '实际整改时间',
  `review_time` DATETIME DEFAULT NULL COMMENT '复查时间',
  `review_by` BIGINT DEFAULT NULL COMMENT '复查人ID',
  `review_result` VARCHAR(20) DEFAULT NULL COMMENT '复查结果（PASSED-通过，REJECTED-不通过）',
  `review_opinion` VARCHAR(500) DEFAULT NULL COMMENT '复查意见',
  `deduct_score` DECIMAL(6,2) DEFAULT NULL COMMENT '扣分值',
  `regulation_clause` VARCHAR(500) DEFAULT NULL COMMENT '规范条文',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_hazard_no_tenant` (`hazard_no`, `tenant_id`) COMMENT '隐患编号+租户唯一索引',
  KEY `idx_report_id` (`report_id`) COMMENT '报告ID索引',
  KEY `idx_check_result_id` (`check_result_id`) COMMENT '检查结果明细ID索引',
  KEY `idx_project_id` (`project_id`) COMMENT '项目ID索引',
  KEY `idx_hazard_level` (`hazard_level`) COMMENT '隐患等级索引',
  KEY `idx_hazard_status` (`hazard_status`) COMMENT '隐患状态索引',
  KEY `idx_primary_responsible_id` (`primary_responsible_id`) COMMENT '主责人ID索引',
  KEY `idx_primary_responsible_unit_id` (`primary_responsible_unit_id`) COMMENT '主责单位ID索引',
  KEY `idx_rectify_deadline` (`rectify_deadline`) COMMENT '整改期限索引',
  KEY `idx_project_status` (`project_id`, `hazard_status`) COMMENT '项目ID+隐患状态组合索引',
  KEY `idx_status_deadline` (`hazard_status`, `rectify_deadline`) COMMENT '隐患状态+整改期限组合索引',
  KEY `idx_status_create_time` (`status`, `create_time`) COMMENT '状态+创建时间组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='隐患表';
```

#### 3.6.2 隐患处理记录表

```sql
-- ================================
-- 表名：biz_hazard_record
-- 描述：隐患处理记录表，记录隐患从发现到关闭的完整操作流水
-- ================================
CREATE TABLE `biz_hazard_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `hazard_id` BIGINT NOT NULL COMMENT '隐患ID',
  `record_type` VARCHAR(30) NOT NULL COMMENT '记录类型（DISCOVER-发现，ASSIGN-分配，RECTIFY-整改提交，REVIEW-复查，CLOSE-关闭，REOPEN-重新打开，ESCALATE-升级）',
  `operator_id` BIGINT NOT NULL COMMENT '操作人ID',
  `operator_name` VARCHAR(50) DEFAULT NULL COMMENT '操作人姓名（冗余字段）',
  `content` TEXT DEFAULT NULL COMMENT '处理内容/说明',
  `images` JSON DEFAULT NULL COMMENT '附件图片（JSON数组，存储文件ID列表）',
  `before_status` TINYINT DEFAULT NULL COMMENT '变更前状态',
  `after_status` TINYINT DEFAULT NULL COMMENT '变更后状态',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_hazard_id` (`hazard_id`) COMMENT '隐患ID索引',
  KEY `idx_record_type` (`record_type`) COMMENT '记录类型索引',
  KEY `idx_operator_id` (`operator_id`) COMMENT '操作人ID索引',
  KEY `idx_hazard_type` (`hazard_id`, `record_type`) COMMENT '隐患ID+记录类型组合索引',
  KEY `idx_create_time` (`create_time`) COMMENT '创建时间索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='隐患处理记录表';
```

#### 3.6.3 隐患图片关联表

```sql
-- ================================
-- 表名：biz_hazard_image
-- 描述：隐患图片关联表，管理隐患相关的图片资源（整改前后对比等）
-- ================================
CREATE TABLE `biz_hazard_image` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `hazard_id` BIGINT NOT NULL COMMENT '隐患ID',
  `file_id` BIGINT NOT NULL COMMENT '文件ID（关联sys_file）',
  `image_type` VARCHAR(20) NOT NULL DEFAULT 'DISCOVER' COMMENT '图片类型（DISCOVER-发现时照片，RECTIFY-整改后照片，REVIEW-复查照片）',
  `description` VARCHAR(500) DEFAULT NULL COMMENT '图片描述',
  `sort_order` INT DEFAULT 0 COMMENT '排序号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_hazard_id` (`hazard_id`) COMMENT '隐患ID索引',
  KEY `idx_file_id` (`file_id`) COMMENT '文件ID索引',
  KEY `idx_image_type` (`image_type`) COMMENT '图片类型索引',
  KEY `idx_hazard_type` (`hazard_id`, `image_type`) COMMENT '隐患ID+图片类型组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='隐患图片关联表';
```

---

### 3.7 文件管理模块

#### 3.7.1 文件记录表

```sql
-- ================================
-- 表名：sys_file
-- 描述：文件记录表，统一管理系统中所有上传的文件资源
-- ================================
CREATE TABLE `sys_file` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `file_name` VARCHAR(200) NOT NULL COMMENT '文件原始名称',
  `file_path` VARCHAR(500) NOT NULL COMMENT '文件存储路径',
  `file_url` VARCHAR(500) DEFAULT NULL COMMENT '文件访问URL',
  `file_size` BIGINT DEFAULT NULL COMMENT '文件大小（字节）',
  `file_type` VARCHAR(50) DEFAULT NULL COMMENT '文件MIME类型（如：image/jpeg，application/pdf）',
  `file_ext` VARCHAR(20) DEFAULT NULL COMMENT '文件扩展名（如：jpg，png，pdf）',
  `storage_type` VARCHAR(20) DEFAULT 'LOCAL' COMMENT '存储类型（LOCAL-本地存储，OSS-阿里云OSS，MINIO-MinIO，COS-腾讯云COS）',
  `bucket_name` VARCHAR(100) DEFAULT NULL COMMENT '存储桶名称',
  `file_md5` VARCHAR(64) DEFAULT NULL COMMENT '文件MD5值（用于去重）',
  `business_type` VARCHAR(50) DEFAULT NULL COMMENT '业务类型（HAZARD-隐患图片，REPORT-报告附件，AVATAR-头像，CERTIFICATE-证书等）',
  `business_id` BIGINT DEFAULT NULL COMMENT '业务ID（关联业务表的主键）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_file_md5` (`file_md5`) COMMENT '文件MD5索引',
  KEY `idx_business` (`business_type`, `business_id`) COMMENT '业务类型+业务ID组合索引',
  KEY `idx_storage_type` (`storage_type`) COMMENT '存储类型索引',
  KEY `idx_create_time` (`create_time`) COMMENT '创建时间索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='文件记录表';
```

---

### 3.8 通知模块

#### 3.8.1 通知表

```sql
-- ================================
-- 表名：sys_notification
-- 描述：通知表，存储系统通知、隐患提醒、整改到期提醒等消息
-- ================================
CREATE TABLE `sys_notification` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `title` VARCHAR(200) NOT NULL COMMENT '通知标题',
  `content` TEXT NOT NULL COMMENT '通知内容',
  `notify_type` VARCHAR(30) NOT NULL COMMENT '通知类型（SYSTEM-系统通知，HAZARD-隐患通知，PLAN-计划通知，REPORT-报告通知，REMIND-提醒通知）',
  `send_type` VARCHAR(20) DEFAULT 'IN_APP' COMMENT '发送方式（IN_APP-站内信，SMS-短信，EMAIL-邮件，ALL-全部）',
  `sender_id` BIGINT DEFAULT NULL COMMENT '发送人ID（系统发送时为空）',
  `receiver_id` BIGINT NOT NULL COMMENT '接收人ID',
  `business_type` VARCHAR(50) DEFAULT NULL COMMENT '业务类型',
  `business_id` BIGINT DEFAULT NULL COMMENT '业务ID',
  `is_read` TINYINT DEFAULT 0 COMMENT '是否已读（0-未读，1-已读）',
  `read_time` DATETIME DEFAULT NULL COMMENT '阅读时间',
  `send_time` DATETIME DEFAULT NULL COMMENT '发送时间',
  `expire_time` DATETIME DEFAULT NULL COMMENT '过期时间',
  `priority` TINYINT DEFAULT 0 COMMENT '优先级（0-普通，1-重要，2-紧急）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_receiver_id` (`receiver_id`) COMMENT '接收人ID索引',
  KEY `idx_notify_type` (`notify_type`) COMMENT '通知类型索引',
  KEY `idx_is_read` (`is_read`) COMMENT '已读状态索引',
  KEY `idx_receiver_read` (`receiver_id`, `is_read`) COMMENT '接收人+已读状态组合索引',
  KEY `idx_business` (`business_type`, `business_id`) COMMENT '业务类型+业务ID组合索引',
  KEY `idx_send_time` (`send_time`) COMMENT '发送时间索引',
  KEY `idx_priority` (`priority`) COMMENT '优先级索引',
  KEY `idx_status_create_time` (`status`, `create_time`) COMMENT '状态+创建时间组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='通知表';
```

---

### 3.9 APP离线同步模块

#### 3.9.1 数据变更日志表

```sql
-- ================================
-- 表名：sync_change_log
-- 描述：数据变更日志表，用于APP端增量同步，记录业务数据的增删改操作
-- ================================
CREATE TABLE `sync_change_log` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `table_name` VARCHAR(100) NOT NULL COMMENT '表名',
  `record_id` BIGINT NOT NULL COMMENT '记录主键ID',
  `operation_type` VARCHAR(10) NOT NULL COMMENT '操作类型（INSERT-新增，UPDATE-修改，DELETE-删除）',
  `change_data` JSON DEFAULT NULL COMMENT '变更数据（JSON格式，存储变更后的完整数据或变更字段）',
  `old_data` JSON DEFAULT NULL COMMENT '变更前数据（JSON格式，仅UPDATE时记录）',
  `operator_id` BIGINT DEFAULT NULL COMMENT '操作人ID',
  `operator_device` VARCHAR(50) DEFAULT NULL COMMENT '操作设备标识（APP端设备ID）',
  `sync_status` TINYINT DEFAULT 0 COMMENT '同步状态（0-待同步，1-已同步，2-同步失败）',
  `sync_time` DATETIME DEFAULT NULL COMMENT '同步时间',
  `sync_batch_no` VARCHAR(50) DEFAULT NULL COMMENT '同步批次号',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0-禁用，1-正常）',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `create_by` BIGINT DEFAULT NULL COMMENT '创建人ID',
  `update_by` BIGINT DEFAULT NULL COMMENT '更新人ID',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除（0-未删除，1-已删除）',
  `tenant_id` BIGINT NOT NULL COMMENT '租户ID',
  PRIMARY KEY (`id`),
  KEY `idx_table_record` (`table_name`, `record_id`) COMMENT '表名+记录ID组合索引',
  KEY `idx_operation_type` (`operation_type`) COMMENT '操作类型索引',
  KEY `idx_sync_status` (`sync_status`) COMMENT '同步状态索引',
  KEY `idx_sync_batch_no` (`sync_batch_no`) COMMENT '同步批次号索引',
  KEY `idx_operator_device` (`operator_device`) COMMENT '操作设备索引',
  KEY `idx_create_time` (`create_time`) COMMENT '创建时间索引',
  KEY `idx_sync_status_time` (`sync_status`, `create_time`) COMMENT '同步状态+创建时间组合索引',
  KEY `idx_tenant_id` (`tenant_id`) COMMENT '租户ID索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='数据变更日志表';
```

---

## 四、索引设计总结

### 4.1 索引设计原则

| 原则 | 说明 |
|------|------|
| 外键索引 | 所有外键字段（如 project_id, user_id, report_id 等）均建立索引 |
| 租户隔离 | 所有业务表的 tenant_id 字段均建立索引 |
| 状态筛选 | status 字段建立单独索引，status + create_time 建立组合索引 |
| 树形结构 | parent_id 字段建立索引（sys_menu, sys_organization, biz_check_item） |
| 唯一约束 | 编码类字段（如 tenant_code, project_code, report_no）建立唯一索引 |
| 组合查询 | 根据高频查询场景设计组合索引（如 project_id + status） |

### 4.2 核心查询场景索引覆盖

| 查询场景 | 涉及表 | 使用索引 |
|----------|--------|----------|
| 租户登录路由 | sys_tenant, sys_tenant_datasource | uk_tenant_code, uk_tenant_id |
| 用户权限加载 | sys_user, sys_user_role, sys_role_menu, sys_menu | uk_username_tenant, idx_role_id, idx_menu_id |
| 项目列表查询 | biz_project | idx_project_status, idx_status_create_time |
| 巡查体系加载 | biz_inspect_system, biz_check_category, biz_check_item | idx_system_id, idx_category_id, idx_parent_id |
| 问题模板选择 | biz_problem_template | idx_check_item_id, idx_status_sort |
| 报告检查结果 | biz_report_check_result | idx_report_id, idx_report_category, idx_check_status |
| 双轨评分计算 | biz_report_score | idx_report_framework, idx_report_module |
| 隐患整改跟踪 | biz_hazard, biz_hazard_record | idx_hazard_status, idx_status_deadline, idx_hazard_id |
| APP离线同步 | sync_change_log | idx_sync_status_time, idx_operator_device |
| 通知未读查询 | sys_notification | idx_receiver_read |

---

## 五、ER关系说明

### 5.1 核心实体关系

```
sys_tenant 1:1 sys_tenant_datasource          -- 租户与数据源一对一
sys_user N:M sys_role (via sys_user_role)      -- 用户与角色多对多
sys_role N:M sys_menu (via sys_role_menu)      -- 角色与菜单多对多
sys_organization (self-ref: parent_id)         -- 组织架构自关联树形

biz_project 1:N biz_project_unit               -- 项目与单位一对多
biz_project 1:N biz_project_member             -- 项目与成员一对多
biz_project 1:N biz_inspect_plan               -- 项目与巡查计划一对多

biz_inspect_system 1:N biz_check_category      -- 体系与分类一对多
biz_check_category 1:N biz_check_item          -- 分类与检查项一对多
biz_check_item (self-ref: parent_id)           -- 检查项自关联树形
biz_check_item 1:N biz_problem_template        -- 检查项与问题模板一对多

biz_inspect_plan 1:N biz_plan_assignee         -- 计划与人员一对多
biz_inspect_plan 1:1 biz_diagnosis_report      -- 计划与报告一对一

biz_diagnosis_report 1:N biz_report_check_result  -- 报告与检查结果一对多
biz_diagnosis_report 1:N biz_report_score         -- 报告与评分一对多
biz_diagnosis_report 1:N biz_report_tab_data      -- 报告与Tab数据一对多

biz_diagnosis_report 1:N biz_hazard            -- 报告与隐患一对多
biz_hazard 1:N biz_hazard_record               -- 隐患与处理记录一对多
biz_hazard 1:N biz_hazard_image                -- 隐患与图片一对多
```

### 5.2 数据流转关系

```
巡查体系配置 → 巡查计划 → 巡查执行 → 诊治报告 → 隐患整改 → 复查闭环
     ↓              ↓           ↓            ↓           ↓
  检查分类       人员分配    检查结果      评分计算     整改跟踪
  检查项                     问题选择      Tab数据      处理记录
  问题模板                                 隐患生成     图片对比
  评分权重                                              通知推送
  评分规则
  正负面清单
  危大工程
```

---

## 六、枚举值参考

### 6.1 通用状态枚举

| 枚举项 | 值 | 说明 |
|--------|-----|------|
| 状态 | 0/1 | 0-禁用，1-正常 |
| 逻辑删除 | 0/1 | 0-未删除，1-已删除 |

### 6.2 业务枚举

| 枚举名称 | 值 | 说明 |
|----------|-----|------|
| 隐患等级 | I/II/III/IV | I-一级（重大），II-二级（严重），III-三级（一般），IV-四级（轻微） |
| 检查状态 | NORMAL/PROBLEM/SKIPPED | 正常/有问题/甩项 |
| 评分框架 | CONSTRUCTION/SUPERVISION | 施工单位/监理单位 |
| 评分模块 | SITE_SAFETY/CONSTRUCTION_MGMT/BUILDER_MGMT/SUPERVISION_MGMT | 现场安全/施工管理/建设管理/监理管理 |
| 单位类型 | CONSTRUCTION/SUPERVISION/BUILDER/DESIGN | 施工/监理/建设/设计 |
| 计划类型 | REGULAR/SPECIAL/FOLLOW_UP/RANDOM | 定期/专项/跟踪复查/随机抽查 |
| 计划状态 | 0/1/2/3/4 | 待执行/进行中/已完成/已取消/已逾期 |
| 报告状态 | 0/1/2/3/4 | 草稿/待审核/已审核/已发布/已退回 |
| 隐患状态 | 0/1/2/3/4/5 | 待整改/整改中/待复查/已整改/已关闭/已逾期 |
| 通知类型 | SYSTEM/HAZARD/PLAN/REPORT/REMIND | 系统通知/隐患通知/计划通知/报告通知/提醒通知 |
| 同步操作 | INSERT/UPDATE/DELETE | 新增/修改/删除 |
