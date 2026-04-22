# 安全管理巡查诊治系统 - RESTful API 接口文档

> 版本：v1.0.0
> 更新日期：2026-04-21
> 技术栈：Java 17 + Spring Boot 3.x + Spring Cloud Alibaba + MyBatis-Plus
> 网关：APISIX
> 数据库：MySQL 8.0（多租户独立库）+ MongoDB + Redis
> 认证方式：JWT Token（Bearer Token）

---

## 目录

- [1. 通用说明](#1-通用说明)
- [2. auth-service（认证授权）](#2-auth-service认证授权)
- [3. user-service（用户/角色/组织）](#3-user-service用户角色组织)
- [4. tenant-service（租户管理）](#4-tenant-service租户管理)
- [5. project-service（项目管理）](#5-project-service项目管理)
- [6. inspect-service（巡查体系）](#6-inspect-service巡查体系)
- [7. plan-service（诊治计划）](#7-plan-service诊治计划)
- [8. report-service（诊治报告+评分）](#8-report-service诊治报告评分)
- [9. hazard-service（隐患整改）](#9-hazard-service隐患整改)
- [10. file-service（文件服务）](#10-file-service文件服务)
- [11. sync-service（APP离线同步）](#11-sync-serviceapp离线同步)
- [12. stats-service（统计报表）](#12-stats-service统计报表)
- [13. ai-service（AI智能研判）](#13-ai-serviceai智能研判)
- [14. notify-service（通知服务）](#14-notify-service通知服务)
- [15. weather-service（气象对接）](#15-weather-service气象对接)

---

## 1. 通用说明

### 1.1 统一响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": 1710000000000,
  "traceId": "trace-uuid-string"
}
```

### 1.2 统一分页响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [],
    "total": 100,
    "size": 20,
    "current": 1,
    "pages": 5
  },
  "timestamp": 1710000000000,
  "traceId": "trace-uuid-string"
}
```

### 1.3 统一错误码

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证（Token无效或过期） |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 409 | 资源冲突（如名称重复） |
| 500 | 服务器内部错误 |
| 10001 | 租户不存在或已禁用 |
| 10002 | 用户名或密码错误 |
| 10003 | Token已过期 |
| 10004 | 重复操作 |
| 20001 | 巡查体系不存在 |
| 20002 | 检查项不存在 |
| 20003 | 问题模板不存在 |
| 20004 | 检查项层级超限（最多3级） |
| 30001 | 报告不存在 |
| 30002 | 报告状态不允许此操作 |
| 40001 | 隐患不存在 |
| 40002 | 整改任务已超时 |

### 1.4 通用请求头

| 请求头 | 必填 | 说明 |
|--------|------|------|
| Authorization | 是 | `Bearer {jwt_token}` |
| X-Tenant-Id | 是 | 租户ID |
| X-Trace-Id | 否 | 链路追踪ID（网关自动注入） |
| Content-Type | 是 | `application/json`（文件上传除外） |

### 1.5 通用枚举值

**隐患等级（HazardLevel）**

| 值 | 说明 |
|----|------|
| GENERAL | 一般隐患 |
| MAJOR | 重大隐患 |

**检查状态（CheckStatus）**

| 值 | 说明 |
|----|------|
| NORMAL | 正常 |
| PROBLEM | 有问题 |
| SKIPPED | 甩项 |

**报告状态（ReportStatus）**

| 值 | 说明 |
|----|------|
| DRAFT | 草稿 |
| SUBMITTED | 已提交 |
| APPROVED | 审核通过 |
| REJECTED | 审核驳回 |

**隐患状态（HazardStatus）**

| 值 | 说明 |
|----|------|
| PENDING | 待派发 |
| ASSIGNED | 已派发 |
| RECTIFYING | 整改中 |
| REVIEWING | 待复查 |
| PASSED | 复查通过 |
| RETURNED | 复查打回 |
| CLOSED | 已关闭 |

---

## 2. auth-service（认证授权）

### 2.1 用户登录

- **URL**: `POST /api/v1/auth/login`
- **描述**: 用户登录，返回JWT Token和刷新Token
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | String | 是 | 用户名 |
| password | String | 是 | 密码（RSA加密传输） |
| tenantCode | String | 是 | 租户编码 |
| captchaKey | String | 是 | 验证码Key |
| captchaValue | String | 是 | 验证码值 |

- **请求示例**:
```json
{
  "username": "zhangsan",
  "password": "RSA_ENCRYPTED_STRING",
  "tenantCode": "DEMO_TENANT",
  "captchaKey": "cap_abc123",
  "captchaValue": "a3x5"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiJ9...",
    "refreshToken": "eyJhbGciOiJIUzI1NiJ9...",
    "expiresIn": 7200,
    "refreshExpiresIn": 604800,
    "userId": "usr_100001",
    "username": "zhangsan",
    "realName": "张三",
    "tenantId": "tnt_200001",
    "tenantName": "示例建设集团",
    "roles": ["ADMIN", "INSPECTOR"],
    "permissions": ["inspect:create", "report:approve"]
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 密码使用RSA公钥加密传输，后端使用私钥解密
  2. 登录失败5次锁定账号30分钟
  3. Token有效期2小时，刷新Token有效期7天
  4. 登录成功后将Token写入Redis，支持强制下线

---

### 2.2 用户登出

- **URL**: `POST /api/v1/auth/logout`
- **描述**: 用户登出，使Token失效
- **请求参数**: 无

- **请求示例**: 无

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 将当前Token加入Redis黑名单
  2. 清除用户相关的缓存信息

---

### 2.3 刷新Token

- **URL**: `POST /api/v1/auth/refresh-token`
- **描述**: 使用刷新Token获取新的访问Token
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| refreshToken | String | 是 | 刷新Token |

- **请求示例**:
```json
{
  "refreshToken": "eyJhbGciOiJIUzI1NiJ9..."
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiJ9...",
    "refreshToken": "eyJhbGciOiJIUzI1NiJ9...",
    "expiresIn": 7200,
    "refreshExpiresIn": 604800
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 刷新Token只能使用一次，使用后旧Token立即失效
  2. 刷新Token过期后需重新登录

---

### 2.4 获取验证码

- **URL**: `GET /api/v1/auth/captcha`
- **描述**: 获取图形验证码
- **请求参数**: 无

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "captchaKey": "cap_abc123",
    "captchaImage": "data:image/png;base64,iVBORw0KGgo..."
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 2.5 获取当前用户信息

- **URL**: `GET /api/v1/auth/current-user`
- **描述**: 获取当前登录用户的详细信息及权限
- **请求参数**: 无

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "userId": "usr_100001",
    "username": "zhangsan",
    "realName": "张三",
    "phone": "13800138000",
    "email": "zhangsan@example.com",
    "avatar": "https://file.example.com/avatar/usr_100001.jpg",
    "orgId": "org_300001",
    "orgName": "安全管理部",
    "roles": [
      {
        "roleId": "role_400001",
        "roleName": "系统管理员",
        "roleCode": "ADMIN"
      }
    ],
    "permissions": [
      "inspect:create", "inspect:update", "inspect:delete",
      "report:create", "report:approve",
      "hazard:assign", "hazard:review"
    ],
    "tenantId": "tnt_200001",
    "tenantName": "示例建设集团"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

## 3. user-service（用户/角色/组织）

### 3.1 用户列表

- **URL**: `GET /api/v1/users`
- **描述**: 分页查询用户列表，支持多条件筛选
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词（姓名/用户名/手机号） |
| orgId | String | 否 | 组织ID |
| roleId | String | 否 | 角色ID |
| status | Integer | 否 | 状态：0-禁用，1-启用 |
| current | Integer | 否 | 当前页码，默认1 |
| size | Integer | 否 | 每页条数，默认20 |

- **请求示例**:
```
GET /api/v1/users?keyword=张&orgId=org_300001&current=1&size=20
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "userId": "usr_100001",
        "username": "zhangsan",
        "realName": "张三",
        "phone": "13800138000",
        "email": "zhangsan@example.com",
        "avatar": "https://file.example.com/avatar/usr_100001.jpg",
        "orgId": "org_300001",
        "orgName": "安全管理部",
        "roleNames": ["系统管理员"],
        "status": 1,
        "lastLoginTime": "2026-04-20 14:30:00",
        "createTime": "2026-01-15 10:00:00"
      }
    ],
    "total": 56,
    "size": 20,
    "current": 1,
    "pages": 3
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.2 创建用户

- **URL**: `POST /api/v1/users`
- **描述**: 创建新用户
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | String | 是 | 用户名（唯一） |
| password | String | 是 | 初始密码 |
| realName | String | 是 | 真实姓名 |
| phone | String | 否 | 手机号 |
| email | String | 否 | 邮箱 |
| orgId | String | 是 | 所属组织ID |
| roleIds | List\<String\> | 是 | 角色ID列表 |
| position | String | 否 | 职位 |
| remark | String | 否 | 备注 |

- **请求示例**:
```json
{
  "username": "lisi",
  "password": "RSA_ENCRYPTED_STRING",
  "realName": "李四",
  "phone": "13900139000",
  "email": "lisi@example.com",
  "orgId": "org_300001",
  "roleIds": ["role_400002"],
  "position": "安全员"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "userId": "usr_100002"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 用户名在租户内唯一
  2. 手机号在租户内唯一
  3. 初始密码需在首次登录时强制修改

---

### 3.3 更新用户

- **URL**: `PUT /api/v1/users/{userId}`
- **描述**: 更新用户信息
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| realName | String | 否 | 真实姓名 |
| phone | String | 否 | 手机号 |
| email | String | 否 | 邮箱 |
| orgId | String | 否 | 所属组织ID |
| roleIds | List\<String\> | 否 | 角色ID列表 |
| position | String | 否 | 职位 |
| status | Integer | 否 | 状态：0-禁用，1-启用 |
| remark | String | 否 | 备注 |

- **请求示例**:
```json
{
  "realName": "李四（已更新）",
  "phone": "13900139001",
  "roleIds": ["role_400002", "role_400003"]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.4 删除用户

- **URL**: `DELETE /api/v1/users/{userId}`
- **描述**: 删除用户（逻辑删除）
- **请求参数**: 路径参数 `userId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 不能删除自己
  2. 已关联未完成巡查任务的用户不能删除

---

### 3.5 重置密码

- **URL**: `PUT /api/v1/users/{userId}/reset-password`
- **描述**: 管理员重置用户密码
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| newPassword | String | 是 | 新密码（RSA加密） |

- **请求示例**:
```json
{
  "newPassword": "RSA_ENCRYPTED_STRING"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.6 修改密码

- **URL**: `PUT /api/v1/users/change-password`
- **描述**: 用户修改自己的密码
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| oldPassword | String | 是 | 旧密码（RSA加密） |
| newPassword | String | 是 | 新密码（RSA加密） |

- **请求示例**:
```json
{
  "oldPassword": "RSA_ENCRYPTED_STRING",
  "newPassword": "RSA_ENCRYPTED_STRING"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.7 角色列表

- **URL**: `GET /api/v1/roles`
- **描述**: 查询角色列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词（角色名称/编码） |
| status | Integer | 否 | 状态 |

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "roleId": "role_400001",
      "roleName": "系统管理员",
      "roleCode": "ADMIN",
      "description": "系统管理员，拥有所有权限",
      "userCount": 3,
      "status": 1,
      "builtIn": true,
      "createTime": "2026-01-01 00:00:00"
    },
    {
      "roleId": "role_400002",
      "roleName": "安全巡查员",
      "roleCode": "INSPECTOR",
      "description": "负责现场巡查检查",
      "userCount": 15,
      "status": 1,
      "builtIn": false,
      "createTime": "2026-01-15 10:00:00"
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.8 创建角色

- **URL**: `POST /api/v1/roles`
- **描述**: 创建新角色
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| roleName | String | 是 | 角色名称 |
| roleCode | String | 是 | 角色编码（唯一） |
| description | String | 否 | 角色描述 |
| permissionIds | List\<String\> | 否 | 权限ID列表 |
| menuIds | List\<String\> | 否 | 菜单ID列表 |

- **请求示例**:
```json
{
  "roleName": "项目安全主管",
  "roleCode": "PROJECT_SAFETY_MANAGER",
  "description": "项目级别的安全管理负责人",
  "permissionIds": ["perm_001", "perm_002", "perm_005"],
  "menuIds": ["menu_001", "menu_002", "menu_003"]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "roleId": "role_400005"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.9 更新角色

- **URL**: `PUT /api/v1/roles/{roleId}`
- **描述**: 更新角色信息及权限
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| roleName | String | 否 | 角色名称 |
| description | String | 否 | 角色描述 |
| permissionIds | List\<String\> | 否 | 权限ID列表 |
| menuIds | List\<String\> | 否 | 菜单ID列表 |
| status | Integer | 否 | 状态 |

- **请求示例**:
```json
{
  "roleName": "项目安全主管（修订）",
  "permissionIds": ["perm_001", "perm_002", "perm_005", "perm_008"],
  "menuIds": ["menu_001", "menu_002", "menu_003", "menu_005"]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 内置角色（builtIn=true）不可修改角色编码
  2. 修改权限后，在线用户的权限实时生效（通过Redis Pub/Sub通知）

---

### 3.10 删除角色

- **URL**: `DELETE /api/v1/roles/{roleId}`
- **描述**: 删除角色
- **请求参数**: 路径参数 `roleId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 内置角色不可删除
  2. 已分配给用户的角色不可删除，需先解除关联

---

### 3.11 获取组织架构树

- **URL**: `GET /api/v1/orgs/tree`
- **描述**: 获取组织架构树形结构
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| includeUsers | Boolean | 否 | 是否包含用户列表，默认false |
| status | Integer | 否 | 组织状态筛选 |

- **请求示例**:
```
GET /api/v1/orgs/tree?includeUsers=true
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "orgId": "org_300001",
      "orgName": "安全管理部",
      "orgCode": "SAFETY_DEPT",
      "parentId": null,
      "leader": "张三",
      "sort": 1,
      "status": 1,
      "children": [
        {
          "orgId": "org_300002",
          "orgName": "巡查一组",
          "orgCode": "INSPECT_TEAM_1",
          "parentId": "org_300001",
          "leader": "李四",
          "sort": 1,
          "status": 1,
          "children": [],
          "users": [
            {
              "userId": "usr_100003",
              "realName": "王五",
              "position": "安全员"
            }
          ]
        }
      ],
      "users": [
        {
          "userId": "usr_100001",
          "realName": "张三",
          "position": "安全总监"
        }
      ]
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.12 创建组织

- **URL**: `POST /api/v1/orgs`
- **描述**: 创建组织节点
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| orgName | String | 是 | 组织名称 |
| orgCode | String | 是 | 组织编码（唯一） |
| parentId | String | 否 | 父组织ID，为空则为顶级 |
| leader | String | 否 | 负责人 |
| sort | Integer | 否 | 排序号 |
| remark | String | 否 | 备注 |

- **请求示例**:
```json
{
  "orgName": "巡查二组",
  "orgCode": "INSPECT_TEAM_2",
  "parentId": "org_300001",
  "leader": "赵六",
  "sort": 2
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "orgId": "org_300003"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.13 更新组织

- **URL**: `PUT /api/v1/orgs/{orgId}`
- **描述**: 更新组织信息
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| orgName | String | 否 | 组织名称 |
| leader | String | 否 | 负责人 |
| parentId | String | 否 | 父组织ID |
| sort | Integer | 否 | 排序号 |
| status | Integer | 否 | 状态 |
| remark | String | 否 | 备注 |

- **请求示例**:
```json
{
  "orgName": "巡查二组（修订）",
  "leader": "钱七"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 3.14 删除组织

- **URL**: `DELETE /api/v1/orgs/{orgId}`
- **描述**: 删除组织节点
- **请求参数**: 路径参数 `orgId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 有子组织的节点不可删除，需先删除子组织
  2. 有用户的组织不可删除，需先迁移用户

---

## 4. tenant-service（租户管理）

### 4.1 租户列表

- **URL**: `GET /api/v1/tenants`
- **描述**: 查询租户列表（平台管理员接口）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词 |
| status | Integer | 否 | 状态 |
| current | Integer | 否 | 当前页码 |
| size | Integer | 否 | 每页条数 |

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "tenantId": "tnt_200001",
        "tenantName": "示例建设集团",
        "tenantCode": "DEMO_TENANT",
        "contactName": "张总",
        "contactPhone": "13800138000",
        "expireDate": "2027-12-31",
        "userCount": 56,
        "projectCount": 8,
        "status": 1,
        "createTime": "2026-01-01 00:00:00"
      }
    ],
    "total": 10,
    "size": 20,
    "current": 1,
    "pages": 1
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 4.2 创建租户

- **URL**: `POST /api/v1/tenants`
- **描述**: 创建新租户（平台管理员接口），自动创建独立数据库
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| tenantName | String | 是 | 租户名称 |
| tenantCode | String | 是 | 租户编码（唯一） |
| contactName | String | 是 | 联系人姓名 |
| contactPhone | String | 是 | 联系人手机 |
| expireDate | String | 是 | 到期日期（yyyy-MM-dd） |
| packageType | String | 是 | 套餐类型：BASIC/STANDARD/PREMIUM |
| adminUsername | String | 是 | 管理员用户名 |
| adminPassword | String | 是 | 管理员密码 |
| adminRealName | String | 是 | 管理员真实姓名 |

- **请求示例**:
```json
{
  "tenantName": "新建建筑公司",
  "tenantCode": "NEW_BUILDING",
  "contactName": "王总",
  "contactPhone": "13700137000",
  "expireDate": "2027-06-30",
  "packageType": "STANDARD",
  "adminUsername": "admin_wang",
  "adminPassword": "RSA_ENCRYPTED_STRING",
  "adminRealName": "王建国"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "tenantId": "tnt_200002"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 创建租户时自动创建独立数据库（通过Flyway执行DDL）
  2. 自动初始化默认角色、默认巡查体系模板
  3. 创建管理员账号并发送短信通知

---

## 5. project-service（项目管理）

### 5.1 项目列表

- **URL**: `GET /api/v1/projects`
- **描述**: 分页查询项目列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词（项目名称/编号） |
| status | Integer | 否 | 项目状态：0-筹备中，1-在建，2-已竣工，3-已停工 |
| projectType | String | 否 | 项目类型 |
| current | Integer | 否 | 当前页码 |
| size | Integer | 否 | 每页条数 |

- **请求示例**:
```
GET /api/v1/projects?keyword=住宅&status=1&current=1&size=20
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "projectId": "prj_500001",
        "projectName": "阳光花园住宅小区一期",
        "projectCode": "YG-2026-001",
        "projectType": "HOUSING",
        "status": 1,
        "statusName": "在建",
        "address": "北京市朝阳区XX路XX号",
        "area": 150000,
        "startDate": "2026-01-15",
        "endDate": "2027-12-31",
        "principalName": "张三",
        "safetyOfficerName": "李四",
        "inspectSystemCount": 3,
        "unresolvedHazardCount": 5,
        "createTime": "2026-01-10 08:00:00"
      }
    ],
    "total": 8,
    "size": 20,
    "current": 1,
    "pages": 1
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 5.2 创建项目

- **URL**: `POST /api/v1/projects`
- **描述**: 创建新项目
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| projectName | String | 是 | 项目名称 |
| projectCode | String | 是 | 项目编号（唯一） |
| projectType | String | 是 | 项目类型：HOUSING/COMMERCIAL/INFRASTRUCTURE/MUNICIPAL |
| status | Integer | 否 | 项目状态，默认0 |
| address | String | 是 | 项目地址 |
| area | Double | 否 | 建筑面积（平方米） |
| startDate | String | 是 | 开工日期（yyyy-MM-dd） |
| endDate | String | 是 | 竣工日期（yyyy-MM-dd） |
| principalId | String | 是 | 项目负责人ID |
| safetyOfficerId | String | 否 | 安全管理员ID |
| description | String | 否 | 项目描述 |
| longitude | Double | 否 | 经度 |
| latitude | Double | 否 | 纬度 |

- **请求示例**:
```json
{
  "projectName": "阳光花园住宅小区二期",
  "projectCode": "YG-2026-002",
  "projectType": "HOUSING",
  "address": "北京市朝阳区YY路YY号",
  "area": 200000,
  "startDate": "2026-06-01",
  "endDate": "2028-12-31",
  "principalId": "usr_100001",
  "safetyOfficerId": "usr_100002",
  "description": "二期工程包含5栋高层住宅楼",
  "longitude": 116.468298,
  "latitude": 39.915168
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "projectId": "prj_500002"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 5.3 项目详情

- **URL**: `GET /api/v1/projects/{projectId}`
- **描述**: 获取项目详细信息
- **请求参数**: 路径参数 `projectId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "projectId": "prj_500001",
    "projectName": "阳光花园住宅小区一期",
    "projectCode": "YG-2026-001",
    "projectType": "HOUSING",
    "status": 1,
    "statusName": "在建",
    "address": "北京市朝阳区XX路XX号",
    "area": 150000,
    "startDate": "2026-01-15",
    "endDate": "2027-12-31",
    "principalId": "usr_100001",
    "principalName": "张三",
    "safetyOfficerId": "usr_100002",
    "safetyOfficerName": "李四",
    "description": "一期工程包含3栋高层住宅楼及配套设施",
    "longitude": 116.468298,
    "latitude": 39.915168,
    "createTime": "2026-01-10 08:00:00",
    "updateTime": "2026-04-20 16:00:00"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 5.4 更新项目

- **URL**: `PUT /api/v1/projects/{projectId}`
- **描述**: 更新项目信息
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| projectName | String | 否 | 项目名称 |
| address | String | 否 | 项目地址 |
| area | Double | 否 | 建筑面积 |
| endDate | String | 否 | 竣工日期 |
| principalId | String | 否 | 项目负责人ID |
| safetyOfficerId | String | 否 | 安全管理员ID |
| status | Integer | 否 | 项目状态 |
| description | String | 否 | 项目描述 |

- **请求示例**:
```json
{
  "endDate": "2028-06-30",
  "status": 2
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 5.5 删除项目

- **URL**: `DELETE /api/v1/projects/{projectId}`
- **描述**: 删除项目（逻辑删除）
- **请求参数**: 路径参数 `projectId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 已关联未完成巡查计划的项目不可删除
  2. 已关联未关闭隐患的项目不可删除

---

### 5.6 项目关联单位管理

- **URL**: `GET /api/v1/projects/{projectId}/units`
- **描述**: 获取项目关联的单位列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| unitType | String | 否 | 单位类型：CONSTRUCTION(施工单位)/SUPERVISION(监理单位)/OWNER(建设单位)/DESIGN(设计单位) |

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "unitId": "unit_600001",
      "unitName": "中建一局",
      "unitType": "CONSTRUCTION",
      "unitTypeName": "施工单位",
      "contactName": "王工",
      "contactPhone": "13800138001",
      "createTime": "2026-01-10 08:00:00"
    },
    {
      "unitId": "unit_600002",
      "unitName": "监理公司A",
      "unitType": "SUPERVISION",
      "unitTypeName": "监理单位",
      "contactName": "李工",
      "contactPhone": "13800138002",
      "createTime": "2026-01-10 08:00:00"
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 5.7 添加项目关联单位

- **URL**: `POST /api/v1/projects/{projectId}/units`
- **描述**: 为项目添加关联单位
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| unitName | String | 是 | 单位名称 |
| unitType | String | 是 | 单位类型 |
| contactName | String | 是 | 联系人姓名 |
| contactPhone | String | 是 | 联系人手机 |
| remark | String | 否 | 备注 |

- **请求示例**:
```json
{
  "unitName": "设计院B",
  "unitType": "DESIGN",
  "contactName": "赵工",
  "contactPhone": "13800138003",
  "remark": "施工图设计单位"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "unitId": "unit_600003"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 5.8 删除项目关联单位

- **URL**: `DELETE /api/v1/projects/{projectId}/units/{unitId}`
- **描述**: 移除项目关联单位
- **请求参数**: 路径参数 `projectId`、`unitId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 5.9 项目关联体系

- **URL**: `GET /api/v1/projects/{projectId}/inspect-systems`
- **描述**: 获取项目关联的巡查体系列表
- **请求参数**: 无

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "relationId": "rel_700001",
      "systemId": "sys_800001",
      "systemName": "建筑施工安全巡查体系",
      "systemVersion": "V2.0",
      "bindTime": "2026-02-01 10:00:00",
      "reportCount": 12,
      "lastReportTime": "2026-04-18 16:30:00"
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 5.10 项目绑定巡查体系

- **URL**: `POST /api/v1/projects/{projectId}/inspect-systems`
- **描述**: 将巡查体系绑定到项目
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| systemId | String | 是 | 巡查体系ID |

- **请求示例**:
```json
{
  "systemId": "sys_800001"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "relationId": "rel_700002"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 同一体系不可重复绑定到同一项目
  2. 绑定后项目可基于该体系创建巡查计划

---

### 5.11 项目解绑巡查体系

- **URL**: `DELETE /api/v1/projects/{projectId}/inspect-systems/{systemId}`
- **描述**: 解除项目与巡查体系的绑定
- **请求参数**: 路径参数 `projectId`、`systemId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 已关联未完成巡查计划的体系不可解绑

---

## 6. inspect-service（巡查体系）

> 巡查体系是系统最核心的业务模块，管理三级检查项树、问题模板、权重配置等。

### 6.1 体系列表

- **URL**: `GET /api/v1/inspect-systems`
- **描述**: 分页查询巡查体系列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词（体系名称/编号） |
| status | Integer | 否 | 状态：0-草稿，1-已发布，2-已停用 |
| category | String | 否 | 分类 |
| current | Integer | 否 | 当前页码 |
| size | Integer | 否 | 每页条数 |

- **请求示例**:
```
GET /api/v1/inspect-systems?keyword=建筑&status=1&current=1&size=20
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "systemId": "sys_800001",
        "systemName": "建筑施工安全巡查体系",
        "systemCode": "BUILD_SAFETY_V2",
        "version": "V2.0",
        "status": 1,
        "statusName": "已发布",
        "category": "建筑施工",
        "description": "适用于房屋建筑工程的安全巡查检查",
        "checkItemCount": 156,
        "problemTemplateCount": 320,
        "bindProjectCount": 3,
        "creatorName": "张三",
        "publishTime": "2026-02-01 10:00:00",
        "createTime": "2026-01-15 08:00:00",
        "updateTime": "2026-04-10 14:00:00"
      }
    ],
    "total": 5,
    "size": 20,
    "current": 1,
    "pages": 1
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.2 创建体系

- **URL**: `POST /api/v1/inspect-systems`
- **描述**: 创建新的巡查体系
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| systemName | String | 是 | 体系名称 |
| systemCode | String | 是 | 体系编号（唯一） |
| version | String | 否 | 版本号，默认V1.0 |
| category | String | 否 | 分类 |
| description | String | 否 | 体系描述 |
| copyFromSystemId | String | 否 | 从已有体系复制，传入源体系ID |

- **请求示例**:
```json
{
  "systemName": "市政工程安全巡查体系",
  "systemCode": "MUNICIPAL_SAFETY_V1",
  "version": "V1.0",
  "category": "市政工程",
  "description": "适用于市政道路、桥梁等工程的安全巡查",
  "copyFromSystemId": null
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "systemId": "sys_800002"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 体系编号在租户内唯一
  2. 创建时状态为草稿（status=0）
  3. 若传入 `copyFromSystemId`，则复制源体系的检查项树、问题模板、权重配置

---

### 6.3 体系详情

- **URL**: `GET /api/v1/inspect-systems/{systemId}`
- **描述**: 获取体系详细信息（含统计摘要）
- **请求参数**: 路径参数 `systemId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "systemId": "sys_800001",
    "systemName": "建筑施工安全巡查体系",
    "systemCode": "BUILD_SAFETY_V2",
    "version": "V2.0",
    "status": 1,
    "statusName": "已发布",
    "category": "建筑施工",
    "description": "适用于房屋建筑工程的安全巡查检查",
    "checkItemCount": 156,
    "level1Count": 8,
    "level2Count": 42,
    "level3Count": 106,
    "problemTemplateCount": 320,
    "weightConfig": {
      "trackAScore": 60,
      "trackBScore": 40,
      "description": "A轨：管理行为评分（60分），B轨：现场实体评分（40分）"
    },
    "creatorName": "张三",
    "publishTime": "2026-02-01 10:00:00",
    "createTime": "2026-01-15 08:00:00",
    "updateTime": "2026-04-10 14:00:00"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.4 更新体系

- **URL**: `PUT /api/v1/inspect-systems/{systemId}`
- **描述**: 更新体系基本信息
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| systemName | String | 否 | 体系名称 |
| category | String | 否 | 分类 |
| description | String | 否 | 体系描述 |

- **请求示例**:
```json
{
  "systemName": "建筑施工安全巡查体系（修订版）",
  "description": "适用于房屋建筑工程的安全巡查检查，2026年4月修订"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 已发布的体系修改后自动变为草稿状态
  2. 体系编号和版本号不可修改

---

### 6.5 复制体系

- **URL**: `POST /api/v1/inspect-systems/{systemId}/copy`
- **描述**: 复制已有体系，生成新体系（含检查项树、问题模板、权重配置）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| newName | String | 是 | 新体系名称 |
| newCode | String | 是 | 新体系编号 |

- **请求示例**:
```json
{
  "newName": "建筑施工安全巡查体系-项目定制版",
  "newCode": "BUILD_SAFETY_V2_CUSTOM"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "systemId": "sys_800003"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 深度复制：检查项树结构、问题模板、权重配置、正负面清单、危大工程配置全部复制
  2. 新体系状态为草稿
  3. 问题模板中的图片附件创建副本

---

### 6.6 删除体系

- **URL**: `DELETE /api/v1/inspect-systems/{systemId}`
- **描述**: 删除巡查体系（逻辑删除）
- **请求参数**: 路径参数 `systemId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 已发布的体系不可删除，需先停用
  2. 已绑定项目的体系不可删除，需先解绑

---

### 6.7 发布体系

- **URL**: `POST /api/v1/inspect-systems/{systemId}/publish`
- **描述**: 发布巡查体系，使其可用于创建巡查计划
- **请求参数**: 无

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 发布前校验：至少包含1个一级检查项
  2. 发布后不可直接修改，需创建新版本

---

### 6.8 获取检查项树

- **URL**: `GET /api/v1/inspect-systems/{systemId}/check-items/tree`
- **描述**: 获取体系的完整三级检查项树结构
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| includeTemplates | Boolean | 否 | 是否包含问题模板列表，默认false |
| includeWeight | Boolean | 否 | 是否包含权重信息，默认false |

- **请求示例**:
```
GET /api/v1/inspect-systems/sys_800001/check-items/tree?includeTemplates=true&includeWeight=true
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "itemId": "item_900001",
      "itemName": "安全管理",
      "itemCode": "A",
      "level": 1,
      "parentId": null,
      "sort": 1,
      "weight": 15.0,
      "track": "A",
      "description": "安全管理相关检查项",
      "templateCount": 8,
      "children": [
        {
          "itemId": "item_900002",
          "itemName": "安全责任制",
          "itemCode": "A.1",
          "level": 2,
          "parentId": "item_900001",
          "sort": 1,
          "weight": 5.0,
          "track": "A",
          "description": "安全生产责任制落实情况",
          "templateCount": 3,
          "children": [
            {
              "itemId": "item_900003",
              "itemName": "安全生产责任制签订",
              "itemCode": "A.1.1",
              "level": 3,
              "parentId": "item_900002",
              "sort": 1,
              "weight": 2.0,
              "track": "A",
              "description": "各级人员安全生产责任制是否签订",
              "templateCount": 2,
              "children": [],
              "templates": [
                {
                  "templateId": "tpl_100001",
                  "description": "未签订安全生产责任书",
                  "hazardLevel": "MAJOR",
                  "deductScore": 2.0,
                  "rectifySuggestion": "立即组织各级人员签订安全生产责任书，明确安全职责",
                  "rectifyDeadline": 7,
                  "regulation": "《建筑施工安全检查标准》JGJ59-2011 第3.1.1条",
                  "mainResponsibility": "项目经理",
                  "subResponsibility": "安全总监",
                  "hasPhoto": true,
                  "photoExample": "https://file.example.com/template/photo/tpl_100001.jpg"
                }
              ]
            }
          ],
          "templates": []
        }
      ],
      "templates": []
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.9 创建检查项

- **URL**: `POST /api/v1/inspect-systems/{systemId}/check-items`
- **描述**: 在体系中创建检查项（支持在任意层级下创建子项）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| itemName | String | 是 | 检查项名称 |
| parentId | String | 否 | 父检查项ID，为空则为一级项 |
| sort | Integer | 否 | 排序号 |
| weight | Double | 否 | 权重（百分比） |
| track | String | 否 | 评分轨道：A-管理行为，B-现场实体 |
| description | String | 否 | 检查项说明 |

- **请求示例**:
```json
{
  "itemName": "文明施工",
  "parentId": null,
  "sort": 2,
  "weight": 10.0,
  "track": "B",
  "description": "文明施工相关检查项"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "itemId": "item_900010",
    "itemCode": "B"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 检查项最多支持3级（一级->二级->三级）
  2. 在一级项下创建为二级，在二级项下创建为三级
  3. 在三级项下不允许再创建子项
  4. 检查项编码（itemCode）由后端自动生成（如A、A.1、A.1.1）

---

### 6.10 更新检查项

- **URL**: `PUT /api/v1/inspect-systems/{systemId}/check-items/{itemId}`
- **描述**: 更新检查项信息
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| itemName | String | 否 | 检查项名称 |
| weight | Double | 否 | 权重 |
| track | String | 否 | 评分轨道 |
| description | String | 否 | 检查项说明 |

- **请求示例**:
```json
{
  "itemName": "文明施工（修订）",
  "weight": 12.0,
  "description": "文明施工相关检查项，包含扬尘治理、噪音控制等"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.11 删除检查项

- **URL**: `DELETE /api/v1/inspect-systems/{systemId}/check-items/{itemId}`
- **描述**: 删除检查项（级联删除子项和关联的问题模板）
- **请求参数**: 路径参数 `systemId`、`itemId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 删除检查项时级联删除其所有子检查项
  2. 级联删除子检查项下的问题模板
  3. 已发布的体系不允许删除检查项

---

### 6.12 检查项排序

- **URL**: `PUT /api/v1/inspect-systems/{systemId}/check-items/sort`
- **描述**: 批量更新同级检查项的排序
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| parentId | String | 是 | 父检查项ID（一级项传null） |
| itemIds | List\<String\> | 是 | 按新顺序排列的检查项ID列表 |

- **请求示例**:
```json
{
  "parentId": null,
  "itemIds": ["item_900001", "item_900010", "item_900011"]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.13 检查项拖拽移动

- **URL**: `PUT /api/v1/inspect-systems/{systemId}/check-items/{itemId}/move`
- **描述**: 拖拽移动检查项到新的父级或调整排序位置
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| targetParentId | String | 是 | 目标父检查项ID |
| targetSort | Integer | 是 | 目标排序位置 |

- **请求示例**:
```json
{
  "targetParentId": "item_900010",
  "targetSort": 2
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 移动后层级不可超过3级
  2. 移动时级联移动所有子项
  3. 移动后自动重新计算检查项编码

---

### 6.14 问题模板列表

- **URL**: `GET /api/v1/inspect-systems/{systemId}/check-items/{itemId}/templates`
- **描述**: 获取检查项下的问题模板列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词 |
| hazardLevel | String | 否 | 隐患等级筛选 |

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "templateId": "tpl_100001",
      "description": "未签订安全生产责任书",
      "hazardLevel": "MAJOR",
      "hazardLevelName": "重大隐患",
      "deductScore": 2.0,
      "rectifySuggestion": "立即组织各级人员签订安全生产责任书，明确安全职责",
      "rectifyDeadline": 7,
      "regulation": "《建筑施工安全检查标准》JGJ59-2011 第3.1.1条",
      "mainResponsibility": "项目经理",
      "subResponsibility": "安全总监",
      "hasPhoto": true,
      "photoExample": "https://file.example.com/template/photo/tpl_100001.jpg",
      "sort": 1,
      "createTime": "2026-01-20 10:00:00"
    },
    {
      "templateId": "tpl_100002",
      "description": "安全责任书内容不完整",
      "hazardLevel": "GENERAL",
      "hazardLevelName": "一般隐患",
      "deductScore": 1.0,
      "rectifySuggestion": "补充完善安全责任书内容，确保覆盖所有岗位",
      "rectifyDeadline": 3,
      "regulation": "《建筑施工安全检查标准》JGJ59-2011 第3.1.2条",
      "mainResponsibility": "项目经理",
      "subResponsibility": null,
      "hasPhoto": false,
      "photoExample": null,
      "sort": 2,
      "createTime": "2026-01-20 10:30:00"
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.15 创建问题模板

- **URL**: `POST /api/v1/inspect-systems/{systemId}/check-items/{itemId}/templates`
- **描述**: 在检查项下创建问题模板
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| description | String | 是 | 问题描述 |
| hazardLevel | String | 是 | 隐患等级：GENERAL/MAJOR |
| deductScore | Double | 是 | 扣分值 |
| rectifySuggestion | String | 否 | 整改建议 |
| rectifyDeadline | Integer | 否 | 整改期限（天） |
| regulation | String | 否 | 规范条文 |
| mainResponsibility | String | 否 | 主责岗位 |
| subResponsibility | String | 否 | 辅责岗位 |
| photoExampleIds | List\<String\> | 否 | 示例照片文件ID列表 |
| sort | Integer | 否 | 排序号 |

- **请求示例**:
```json
{
  "description": "未设置安全警示标志",
  "hazardLevel": "GENERAL",
  "deductScore": 1.0,
  "rectifySuggestion": "在危险区域设置明显的安全警示标志",
  "rectifyDeadline": 3,
  "regulation": "《安全生产法》第三十五条",
  "mainResponsibility": "安全员",
  "subResponsibility": "班组长",
  "photoExampleIds": ["file_110001"],
  "sort": 3
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "templateId": "tpl_100003"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.16 更新问题模板

- **URL**: `PUT /api/v1/inspect-systems/{systemId}/check-items/{itemId}/templates/{templateId}`
- **描述**: 更新问题模板信息
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| description | String | 否 | 问题描述 |
| hazardLevel | String | 否 | 隐患等级 |
| deductScore | Double | 否 | 扣分值 |
| rectifySuggestion | String | 否 | 整改建议 |
| rectifyDeadline | Integer | 否 | 整改期限 |
| regulation | String | 否 | 规范条文 |
| mainResponsibility | String | 否 | 主责岗位 |
| subResponsibility | String | 否 | 辅责岗位 |
| photoExampleIds | List\<String\> | 否 | 示例照片文件ID列表 |
| sort | Integer | 否 | 排序号 |

- **请求示例**:
```json
{
  "description": "未在危险区域设置安全警示标志",
  "deductScore": 1.5,
  "rectifySuggestion": "在基坑周边、临边洞口等危险区域设置明显的安全警示标志，夜间需设警示灯"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.17 删除问题模板

- **URL**: `DELETE /api/v1/inspect-systems/{systemId}/check-items/{itemId}/templates/{templateId}`
- **描述**: 删除问题模板
- **请求参数**: 路径参数 `systemId`、`itemId`、`templateId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.18 获取权重配置

- **URL**: `GET /api/v1/inspect-systems/{systemId}/weight-config`
- **描述**: 获取体系的双轨评分权重配置
- **请求参数**: 无

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "systemId": "sys_800001",
    "trackAScore": 60,
    "trackBScore": 40,
    "skipItemPenaltyRate": 1.5,
    "description": "A轨（管理行为）满分60分，B轨（现场实体）满分40分，甩项按1.5倍扣分",
    "trackAItems": [
      {
        "itemId": "item_900001",
        "itemName": "安全管理",
        "weight": 15.0
      },
      {
        "itemId": "item_900005",
        "itemName": "安全教育",
        "weight": 10.0
      }
    ],
    "trackBItems": [
      {
        "itemId": "item_900010",
        "itemName": "文明施工",
        "weight": 10.0
      },
      {
        "itemId": "item_900015",
        "itemName": "脚手架",
        "weight": 10.0
      }
    ]
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.19 更新权重配置

- **URL**: `PUT /api/v1/inspect-systems/{systemId}/weight-config`
- **描述**: 更新双轨评分权重配置
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| trackAScore | Double | 是 | A轨满分值 |
| trackBScore | Double | 是 | B轨满分值 |
| skipItemPenaltyRate | Double | 否 | 甩项惩罚系数，默认1.5 |
| description | String | 否 | 配置说明 |

- **请求示例**:
```json
{
  "trackAScore": 55,
  "trackBScore": 45,
  "skipItemPenaltyRate": 2.0,
  "description": "A轨55分，B轨45分，甩项按2倍扣分"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. A轨 + B轨满分值必须等于100
  2. 甩项惩罚系数范围：1.0 ~ 3.0
  3. 修改权重后，已有的报告评分不受影响（报告保存时快照权重配置）

---

### 6.20 正负面清单列表

- **URL**: `GET /api/v1/inspect-systems/{systemId}/checklists`
- **描述**: 获取体系的正负面清单列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| type | String | 否 | 清单类型：POSITIVE(正面)/NEGATIVE(负面) |

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "checklistId": "cl_120001",
      "type": "NEGATIVE",
      "typeName": "负面清单",
      "content": "施工现场发现工人未佩戴安全帽",
      "hazardLevel": "MAJOR",
      "deductScore": 3.0,
      "regulation": "《建筑施工作业劳动防护用品配备及使用标准》JGJ184-2009",
      "sort": 1,
      "createTime": "2026-02-15 10:00:00"
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.21 创建正负面清单

- **URL**: `POST /api/v1/inspect-systems/{systemId}/checklists`
- **描述**: 创建正负面清单项
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| type | String | 是 | 清单类型：POSITIVE/NEGATIVE |
| content | String | 是 | 清单内容 |
| hazardLevel | String | 否 | 隐患等级（负面清单必填） |
| deductScore | Double | 否 | 扣分值（负面清单必填） |
| regulation | String | 否 | 规范条文 |
| sort | Integer | 否 | 排序号 |

- **请求示例**:
```json
{
  "type": "POSITIVE",
  "content": "施工现场设置标准化安全通道",
  "regulation": "《建筑施工安全检查标准》JGJ59-2011",
  "sort": 1
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "checklistId": "cl_120002"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.22 更新正负面清单

- **URL**: `PUT /api/v1/inspect-systems/{systemId}/checklists/{checklistId}`
- **描述**: 更新正负面清单项
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| content | String | 否 | 清单内容 |
| hazardLevel | String | 否 | 隐患等级 |
| deductScore | Double | 否 | 扣分值 |
| regulation | String | 否 | 规范条文 |
| sort | Integer | 否 | 排序号 |

- **请求示例**:
```json
{
  "content": "施工现场设置标准化安全通道，宽度不小于1.5米",
  "sort": 1
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.23 删除正负面清单

- **URL**: `DELETE /api/v1/inspect-systems/{systemId}/checklists/{checklistId}`
- **描述**: 删除正负面清单项
- **请求参数**: 路径参数 `systemId`、`checklistId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.24 危大工程配置列表

- **URL**: `GET /api/v1/inspect-systems/{systemId}/dangerous-projects`
- **描述**: 获取体系的危大工程配置列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| category | String | 否 | 危大工程类别 |

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "configId": "dp_130001",
      "category": "DEEP_EXCAVATION",
      "categoryName": "深基坑工程",
      "description": "开挖深度超过5m的基坑",
      "checkItemIds": ["item_900020", "item_900021"],
      "riskLevel": "HIGH",
      "requireSpecialPlan": true,
      "expertReviewRequired": true,
      "createTime": "2026-02-20 10:00:00"
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.25 创建危大工程配置

- **URL**: `POST /api/v1/inspect-systems/{systemId}/dangerous-projects`
- **描述**: 创建危大工程配置
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| category | String | 是 | 危大工程类别：DEEP_EXCAVATION/SCAFFOLD/FORMWORK/CRANE/LIFT/BLASTING 等 |
| description | String | 是 | 描述 |
| checkItemIds | List\<String\> | 否 | 关联的检查项ID列表 |
| riskLevel | String | 是 | 风险等级：LOW/MEDIUM/HIGH |
| requireSpecialPlan | Boolean | 否 | 是否需要专项方案，默认true |
| expertReviewRequired | Boolean | 否 | 是否需要专家论证，默认false |

- **请求示例**:
```json
{
  "category": "SCAFFOLD",
  "description": "搭设高度24m及以上的落地式钢管脚手架",
  "checkItemIds": ["item_900015", "item_900016"],
  "riskLevel": "HIGH",
  "requireSpecialPlan": true,
  "expertReviewRequired": true
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "configId": "dp_130002"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.26 更新危大工程配置

- **URL**: `PUT /api/v1/inspect-systems/{systemId}/dangerous-projects/{configId}`
- **描述**: 更新危大工程配置
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| description | String | 否 | 描述 |
| checkItemIds | List\<String\> | 否 | 关联的检查项ID列表 |
| riskLevel | String | 否 | 风险等级 |
| requireSpecialPlan | Boolean | 否 | 是否需要专项方案 |
| expertReviewRequired | Boolean | 否 | 是否需要专家论证 |

- **请求示例**:
```json
{
  "description": "搭设高度24m及以上的落地式钢管脚手架工程",
  "riskLevel": "HIGH",
  "expertReviewRequired": true
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 6.27 删除危大工程配置

- **URL**: `DELETE /api/v1/inspect-systems/{systemId}/dangerous-projects/{configId}`
- **描述**: 删除危大工程配置
- **请求参数**: 路径参数 `systemId`、`configId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

## 7. plan-service（诊治计划）

### 7.1 计划列表

- **URL**: `GET /api/v1/plans`
- **描述**: 分页查询诊治计划列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词 |
| projectId | String | 否 | 项目ID |
| systemId | String | 否 | 体系ID |
| status | String | 否 | 状态：PENDING(待执行)/IN_PROGRESS(进行中)/COMPLETED(已完成)/CANCELLED(已取消) |
| startDate | String | 否 | 计划开始日期（yyyy-MM-dd） |
| endDate | String | 否 | 计划结束日期（yyyy-MM-dd） |
| current | Integer | 否 | 当前页码 |
| size | Integer | 否 | 每页条数 |

- **请求示例**:
```
GET /api/v1/plans?projectId=prj_500001&status=PENDING&current=1&size=20
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "planId": "plan_140001",
        "planName": "4月份安全综合巡查",
        "projectId": "prj_500001",
        "projectName": "阳光花园住宅小区一期",
        "systemId": "sys_800001",
        "systemName": "建筑施工安全巡查体系",
        "planType": "REGULAR",
        "planTypeName": "定期巡查",
        "status": "PENDING",
        "statusName": "待执行",
        "inspectors": [
          { "userId": "usr_100002", "realName": "李四" },
          { "userId": "usr_100003", "realName": "王五" }
        ],
        "planStartDate": "2026-04-25",
        "planEndDate": "2026-04-25",
        "creatorName": "张三",
        "createTime": "2026-04-20 10:00:00"
      }
    ],
    "total": 12,
    "size": 20,
    "current": 1,
    "pages": 1
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 7.2 创建计划

- **URL**: `POST /api/v1/plans`
- **描述**: 创建诊治计划
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| planName | String | 是 | 计划名称 |
| projectId | String | 是 | 项目ID |
| systemId | String | 是 | 巡查体系ID |
| planType | String | 是 | 计划类型：REGULAR(定期)/SPECIAL(专项)/FOLLOW_UP(复查)/EMERGENCY(应急) |
| planStartDate | String | 是 | 计划开始日期（yyyy-MM-dd） |
| planEndDate | String | 是 | 计划结束日期（yyyy-MM-dd） |
| inspectorIds | List\<String\> | 是 | 巡查人员ID列表 |
| description | String | 否 | 计划说明 |
| checkItemIds | List\<String\> | 否 | 指定检查项ID列表（为空则检查全部） |
| cycleConfig | Object | 否 | 周期配置（定期巡查时使用） |

- **请求示例**:
```json
{
  "planName": "4月份安全综合巡查",
  "projectId": "prj_500001",
  "systemId": "sys_800001",
  "planType": "REGULAR",
  "planStartDate": "2026-04-25",
  "planEndDate": "2026-04-25",
  "inspectorIds": ["usr_100002", "usr_100003"],
  "description": "对项目进行全面安全巡查，重点关注脚手架和深基坑",
  "checkItemIds": null,
  "cycleConfig": {
    "cycleType": "MONTHLY",
    "cycleDay": 25
  }
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "planId": "plan_140002"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 项目必须已绑定指定的巡查体系
  2. 巡查人员必须具有安全巡查员角色
  3. 定期巡查支持日/周/月/季度/年周期配置

---

### 7.3 计划详情

- **URL**: `GET /api/v1/plans/{planId}`
- **描述**: 获取计划详细信息
- **请求参数**: 路径参数 `planId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "planId": "plan_140001",
    "planName": "4月份安全综合巡查",
    "projectId": "prj_500001",
    "projectName": "阳光花园住宅小区一期",
    "systemId": "sys_800001",
    "systemName": "建筑施工安全巡查体系",
    "planType": "REGULAR",
    "planTypeName": "定期巡查",
    "status": "PENDING",
    "statusName": "待执行",
    "planStartDate": "2026-04-25",
    "planEndDate": "2026-04-25",
    "inspectors": [
      {
        "userId": "usr_100002",
        "realName": "李四",
        "phone": "13900139000",
        "orgName": "巡查一组"
      }
    ],
    "description": "对项目进行全面安全巡查",
    "checkItemCount": 156,
    "reportCount": 0,
    "cycleConfig": {
      "cycleType": "MONTHLY",
      "cycleDay": 25
    },
    "creatorName": "张三",
    "createTime": "2026-04-20 10:00:00",
    "updateTime": "2026-04-20 10:00:00"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 7.4 更新计划

- **URL**: `PUT /api/v1/plans/{planId}`
- **描述**: 更新计划信息
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| planName | String | 否 | 计划名称 |
| planStartDate | String | 否 | 计划开始日期 |
| planEndDate | String | 否 | 计划结束日期 |
| description | String | 否 | 计划说明 |
| checkItemIds | List\<String\> | 否 | 指定检查项ID列表 |
| cycleConfig | Object | 否 | 周期配置 |

- **请求示例**:
```json
{
  "planName": "4月份安全综合巡查（延期）",
  "planStartDate": "2026-04-28",
  "planEndDate": "2026-04-28"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 已开始执行的计划不可修改日期
  2. 已完成的计划不可修改

---

### 7.5 删除计划

- **URL**: `DELETE /api/v1/plans/{planId}`
- **描述**: 删除计划
- **请求参数**: 路径参数 `planId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**: 已开始执行或已完成的计划不可删除

---

### 7.6 分配巡查人员

- **URL**: `PUT /api/v1/plans/{planId}/inspectors`
- **描述**: 更新计划的巡查人员
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| inspectorIds | List\<String\> | 是 | 巡查人员ID列表 |

- **请求示例**:
```json
{
  "inspectorIds": ["usr_100002", "usr_100003", "usr_100005"]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 至少分配1名巡查人员
  2. 分配变更后通过通知服务提醒相关人员

---

### 7.7 日历视图数据

- **URL**: `GET /api/v1/plans/calendar`
- **描述**: 获取指定月份的巡查计划日历视图数据
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| year | Integer | 是 | 年份 |
| month | Integer | 是 | 月份（1-12） |
| projectId | String | 否 | 项目ID筛选 |

- **请求示例**:
```
GET /api/v1/plans/calendar?year=2026&month=4&projectId=prj_500001
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "date": "2026-04-25",
      "plans": [
        {
          "planId": "plan_140001",
          "planName": "4月份安全综合巡查",
          "projectId": "prj_500001",
          "projectName": "阳光花园住宅小区一期",
          "status": "PENDING",
          "statusName": "待执行",
          "planType": "REGULAR",
          "planTypeName": "定期巡查",
          "inspectorNames": ["李四", "王五"]
        }
      ]
    }
  ],
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

## 8. report-service（诊治报告+评分）

> 报告服务是系统的核心业务模块，负责现场检查结果记录、评分自动计算和报告生成。

### 8.1 创建报告

- **URL**: `POST /api/v1/reports`
- **描述**: 创建诊治报告，关联项目和巡查体系
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| planId | String | 是 | 关联的诊治计划ID |
| projectId | String | 是 | 项目ID |
| systemId | String | 是 | 巡查体系ID |
| reportTitle | String | 是 | 报告标题 |
| inspectorIds | List\<String\> | 是 | 参与巡查的人员ID列表 |
| weather | String | 否 | 天气情况 |
| temperature | String | 否 | 温度 |
| description | String | 否 | 巡查概述 |

- **请求示例**:
```json
{
  "planId": "plan_140001",
  "projectId": "prj_500001",
  "systemId": "sys_800001",
  "reportTitle": "阳光花园一期4月份安全综合巡查报告",
  "inspectorIds": ["usr_100002", "usr_100003"],
  "weather": "晴",
  "temperature": "22°C",
  "description": "本次巡查对项目安全管理、文明施工、脚手架、基坑工程等进行了全面检查"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "reportId": "rpt_150001",
    "status": "DRAFT"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 创建报告时自动快照当前巡查体系的检查项树结构和权重配置
  2. 报告初始状态为DRAFT（草稿）
  3. 同一计划下可创建多份报告（多次巡查）

---

### 8.2 保存检查结果

- **URL**: `POST /api/v1/reports/{reportId}/check-results`
- **描述**: 逐项保存检查结果。APP端只需传检查状态和问题模板ID，后端自动带入模板详情（问题描述/扣分/整改建议等），并自动计算评分。
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| results | List\<Object\> | 是 | 检查结果列表 |

**results 内部结构**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| itemId | String | 是 | 检查项ID |
| checkStatus | String | 是 | 检查状态：NORMAL/PROBLEM/SKIPPED |
| problemTemplateId | String | 条件必填 | 问题模板ID（checkStatus=PROBLEM时必填） |
| skipReason | String | 条件必填 | 甩项原因（checkStatus=SKIPPED时必填） |
| photoIds | List\<String\> | 否 | 现场照片文件ID列表 |
| remark | String | 否 | 备注说明 |

- **请求示例**:
```json
{
  "results": [
    {
      "itemId": "item_900003",
      "checkStatus": "PROBLEM",
      "problemTemplateId": "tpl_100001",
      "photoIds": ["file_160001", "file_160002"],
      "remark": "现场检查发现3人未签订责任书"
    },
    {
      "itemId": "item_900004",
      "checkStatus": "NORMAL",
      "photoIds": [],
      "remark": null
    },
    {
      "itemId": "item_900005",
      "checkStatus": "SKIPPED",
      "skipReason": "该项目尚未开始安全教育，暂不具备检查条件",
      "photoIds": [],
      "remark": null
    },
    {
      "itemId": "item_900010",
      "checkStatus": "PROBLEM",
      "problemTemplateId": "tpl_100010",
      "photoIds": ["file_160003"],
      "remark": "扬尘严重，喷淋设施未开启"
    }
  ]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "reportId": "rpt_150001",
    "savedCount": 4,
    "totalItems": 156,
    "checkedItems": 48,
    "scoreSnapshot": {
      "trackAScore": 52.5,
      "trackBScore": 36.0,
      "totalScore": 88.5,
      "skipCount": 3,
      "skipRate": 1.92,
      "problemCount": 8,
      "normalCount": 37,
      "trackADeduct": 7.5,
      "trackBDeduct": 4.0,
      "skipDeduct": 0.0
    }
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. **问题模板自动带入**：当 `checkStatus=PROBLEM` 且传入 `problemTemplateId` 时，后端自动从问题模板中读取以下字段并保存到检查结果中：
     - `description`（问题描述）
     - `hazardLevel`（隐患等级）
     - `deductScore`（扣分值）
     - `rectifySuggestion`（整改建议）
     - `rectifyDeadline`（整改期限）
     - `regulation`（规范条文）
     - `mainResponsibility`（主责岗位）
     - `subResponsibility`（辅责岗位）
  2. APP端只需传 `checkStatus` + `problemTemplateId`，无需传模板详情
  3. 支持分批保存，每次保存后实时更新评分快照
  4. 甩项（SKIPPED）不扣分，但计入甩项比例

---

### 8.3 评分自动计算

- **URL**: `GET /api/v1/reports/{reportId}/score`
- **描述**: 获取报告的评分计算结果。评分在后端自动完成，基于双轨评分机制和甩项比例计算。
- **请求参数**: 路径参数 `reportId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "reportId": "rpt_150001",
    "scoreSnapshot": {
      "trackA": {
        "name": "管理行为",
        "fullScore": 60,
        "currentScore": 52.5,
        "deductScore": 7.5,
        "itemCount": 80,
        "normalCount": 65,
        "problemCount": 12,
        "skippedCount": 3,
        "skipRate": 3.75,
        "details": [
          {
            "itemId": "item_900001",
            "itemName": "安全管理",
            "weight": 15.0,
            "fullScore": 9.0,
            "currentScore": 7.5,
            "deductScore": 1.5,
            "problemItems": [
              {
                "itemId": "item_900003",
                "itemName": "安全生产责任制签订",
                "status": "PROBLEM",
                "templateId": "tpl_100001",
                "description": "未签订安全生产责任书",
                "deductScore": 1.5
              }
            ]
          }
        ]
      },
      "trackB": {
        "name": "现场实体",
        "fullScore": 40,
        "currentScore": 36.0,
        "deductScore": 4.0,
        "itemCount": 76,
        "normalCount": 68,
        "problemCount": 6,
        "skippedCount": 2,
        "skipRate": 2.63,
        "details": [
          {
            "itemId": "item_900010",
            "itemName": "文明施工",
            "weight": 10.0,
            "fullScore": 4.0,
            "currentScore": 3.0,
            "deductScore": 1.0,
            "problemItems": [
              {
                "itemId": "item_900012",
                "itemName": "扬尘治理",
                "status": "PROBLEM",
                "templateId": "tpl_100010",
                "description": "扬尘严重，喷淋设施未开启",
                "deductScore": 1.0
              }
            ]
          }
        ]
      },
      "totalScore": 88.5,
      "totalFullScore": 100,
      "totalDeduct": 11.5,
      "totalSkipCount": 5,
      "totalSkipRate": 3.21,
      "totalProblemCount": 18,
      "totalNormalCount": 133,
      "totalItemCount": 156,
      "grade": "B",
      "gradeDescription": "合格"
    }
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. **双轨评分机制**：
     - A轨（管理行为）：满分60分，按各检查项权重占比计算扣分
     - B轨（现场实体）：满分40分，按各检查项权重占比计算扣分
     - 总分 = A轨得分 + B轨得分
  2. **甩项比例计算**：
     - 甩项比例 = 甩项数量 / 总检查项数量 * 100%
     - 甩项不扣分，但甩项比例超过阈值（默认20%）时，报告需附加说明
     - 甩项惩罚系数（skipItemPenaltyRate）在权重配置中设置
  3. **评分等级**：
     - A：优秀（>=90分）
     - B：合格（>=75分且<90分）
     - C：基本合格（>=60分且<75分）
     - D：不合格（<60分）
  4. 评分在每次保存检查结果时自动重新计算
  5. 评分结果快照保存，后续修改体系不影响已有报告评分

---

### 8.4 保存报告Tab数据

- **URL**: `PUT /api/v1/reports/{reportId}/tabs/{tabCode}`
- **描述**: 保存报告的各个Tab页数据（报告共11个Tab）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| tabCode | String | 是 | Tab编码（路径参数） |
| content | Object | 是 | Tab内容数据（JSON结构，各Tab不同） |

**Tab编码对照表**:

| Tab编码 | Tab名称 | 说明 |
|---------|---------|------|
| OVERVIEW | 巡查概况 | 巡查基本信息、天气、参与人员等 |
| SAFETY_MGMT | 安全管理 | 安全管理行为检查汇总 |
| CIVILIZED | 文明施工 | 文明施工检查汇总 |
| SCAFFOLD | 脚手架 | 脚手架检查汇总 |
| FORMWORK | 模板支架 | 模板支架检查汇总 |
| EXCAVATION | 基坑工程 | 基坑工程检查汇总 |
| CRANE | 起重吊装 | 起重吊装检查汇总 |
| LIFT | 施工升降机 | 施工升降机检查汇总 |
| ELECTRIC | 临时用电 | 临时用电检查汇总 |
| DANGEROUS | 危大工程 | 危大工程检查汇总 |
| SUMMARY | 综合评价 | 综合评价与改进建议 |

- **请求示例**（以 OVERVIEW Tab 为例）:
```json
{
  "tabCode": "OVERVIEW",
  "content": {
    "projectProgress": "主体结构施工至12层",
    "workerCount": 280,
    "weather": "晴",
    "temperature": "22°C",
    "inspectSummary": "本次巡查覆盖安全管理、文明施工等8个方面，共检查156项，发现问题18项",
    "highlightIssues": [
      "3号塔吊维保记录不完整",
      "B区基坑排水不畅"
    ]
  }
}
```

- **请求示例**（以 SUMMARY Tab 为例）:
```json
{
  "tabCode": "SUMMARY",
  "content": {
    "overallEvaluation": "项目安全管理整体水平良好，但在文明施工和临时用电方面存在不足",
    "improvementSuggestions": [
      "加强扬尘治理，确保喷淋设施正常运行",
      "完善临时用电三级配电二级保护",
      "加强工人安全教育培训频次"
    ],
    "keyRiskPoints": [
      "B区深基坑需加强监测频率",
      "3号塔吊需安排全面维保"
    ]
  }
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 各Tab数据独立保存，支持分批保存
  2. Tab数据存储在MongoDB中（灵活JSON结构）
  3. 保存时记录操作人和操作时间

---

### 8.5 获取报告Tab数据

- **URL**: `GET /api/v1/reports/{reportId}/tabs/{tabCode}`
- **描述**: 获取报告指定Tab的数据
- **请求参数**: 路径参数 `reportId`、`tabCode`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "tabCode": "OVERVIEW",
    "content": {
      "projectProgress": "主体结构施工至12层",
      "workerCount": 280,
      "weather": "晴",
      "temperature": "22°C",
      "inspectSummary": "本次巡查覆盖安全管理、文明施工等8个方面，共检查156项，发现问题18项",
      "highlightIssues": [
        "3号塔吊维保记录不完整",
        "B区基坑排水不畅"
      ]
    },
    "updateTime": "2026-04-25 16:30:00",
    "updateBy": "李四"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 8.6 提交审核

- **URL**: `POST /api/v1/reports/{reportId}/submit`
- **描述**: 提交报告审核
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| submitRemark | String | 否 | 提交说明 |

- **请求示例**:
```json
{
  "submitRemark": "已完成全部检查项，请审核"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 只有DRAFT状态的报告可以提交
  2. 提交时自动触发评分最终计算
  3. 提交后状态变为SUBMITTED
  4. 提交后通过通知服务通知审核人

---

### 8.7 审核通过

- **URL**: `POST /api/v1/reports/{reportId}/approve`
- **描述**: 审核通过报告
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| approveRemark | String | 否 | 审核意见 |

- **请求示例**:
```json
{
  "approveRemark": "审核通过，请按报告要求落实整改"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 只有SUBMITTED状态的报告可以审核
  2. 审核通过后状态变为APPROVED
  3. 审核通过后自动生成隐患整改任务（对PROBLEM状态的检查项）
  4. 通过通知服务通知巡查人员

---

### 8.8 审核驳回

- **URL**: `POST /api/v1/reports/{reportId}/reject`
- **描述**: 审核驳回报告
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| rejectReason | String | 是 | 驳回原因 |

- **请求示例**:
```json
{
  "rejectReason": "第3项检查结果描述不清，请补充照片和详细说明"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 只有SUBMITTED状态的报告可以驳回
  2. 驳回后状态变为REJECTED，巡查人员可修改后重新提交

---

### 8.9 报告列表

- **URL**: `GET /api/v1/reports`
- **描述**: 分页查询报告列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词（报告标题） |
| projectId | String | 否 | 项目ID |
| status | String | 否 | 报告状态 |
| startDate | String | 否 | 开始日期 |
| endDate | String | 否 | 结束日期 |
| scoreMin | Double | 否 | 最低分数 |
| scoreMax | Double | 否 | 最高分数 |
| current | Integer | 否 | 当前页码 |
| size | Integer | 否 | 每页条数 |

- **请求示例**:
```
GET /api/v1/reports?projectId=prj_500001&status=APPROVED&current=1&size=20
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "reportId": "rpt_150001",
        "reportTitle": "阳光花园一期4月份安全综合巡查报告",
        "projectId": "prj_500001",
        "projectName": "阳光花园住宅小区一期",
        "systemName": "建筑施工安全巡查体系",
        "status": "APPROVED",
        "statusName": "审核通过",
        "totalScore": 88.5,
        "grade": "B",
        "problemCount": 18,
        "inspectorNames": ["李四", "王五"],
        "inspectDate": "2026-04-25",
        "createTime": "2026-04-25 08:00:00",
        "approveTime": "2026-04-26 10:00:00"
      }
    ],
    "total": 15,
    "size": 20,
    "current": 1,
    "pages": 1
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 8.10 报告详情

- **URL**: `GET /api/v1/reports/{reportId}`
- **描述**: 获取报告完整详情（含检查结果、评分、Tab数据摘要）
- **请求参数**: 路径参数 `reportId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "reportId": "rpt_150001",
    "reportTitle": "阳光花园一期4月份安全综合巡查报告",
    "projectId": "prj_500001",
    "projectName": "阳光花园住宅小区一期",
    "systemId": "sys_800001",
    "systemName": "建筑施工安全巡查体系",
    "planId": "plan_140001",
    "planName": "4月份安全综合巡查",
    "status": "APPROVED",
    "statusName": "审核通过",
    "weather": "晴",
    "temperature": "22°C",
    "description": "本次巡查对项目安全管理、文明施工、脚手架、基坑工程等进行了全面检查",
    "inspectors": [
      { "userId": "usr_100002", "realName": "李四" },
      { "userId": "usr_100003", "realName": "王五" }
    ],
    "scoreSnapshot": {
      "trackAScore": 52.5,
      "trackBScore": 36.0,
      "totalScore": 88.5,
      "grade": "B",
      "totalProblemCount": 18,
      "totalNormalCount": 133,
      "totalSkipCount": 5,
      "totalItemCount": 156
    },
    "checkResults": [
      {
        "itemId": "item_900003",
        "itemName": "安全生产责任制签订",
        "itemCode": "A.1.1",
        "level": 3,
        "track": "A",
        "checkStatus": "PROBLEM",
        "templateId": "tpl_100001",
        "description": "未签订安全生产责任书",
        "hazardLevel": "MAJOR",
        "deductScore": 2.0,
        "rectifySuggestion": "立即组织各级人员签订安全生产责任书，明确安全职责",
        "rectifyDeadline": 7,
        "regulation": "《建筑施工安全检查标准》JGJ59-2011 第3.1.1条",
        "mainResponsibility": "项目经理",
        "subResponsibility": "安全总监",
        "photoIds": ["file_160001", "file_160002"],
        "remark": "现场检查发现3人未签订责任书"
      }
    ],
    "tabCompletionStatus": {
      "OVERVIEW": true,
      "SAFETY_MGMT": true,
      "CIVILIZED": true,
      "SCAFFOLD": true,
      "FORMWORK": false,
      "EXCAVATION": true,
      "CRANE": false,
      "LIFT": false,
      "ELECTRIC": true,
      "DANGEROUS": false,
      "SUMMARY": true
    },
    "createTime": "2026-04-25 08:00:00",
    "updateTime": "2026-04-26 10:00:00"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 8.11 导出报告PDF

- **URL**: `GET /api/v1/reports/{reportId}/export-pdf`
- **描述**: 导出报告为PDF文件
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| includePhotos | Boolean | 否 | 是否包含现场照片，默认true |
| includeScoreDetail | Boolean | 否 | 是否包含评分明细，默认true |

- **请求示例**:
```
GET /api/v1/reports/rpt_150001/export-pdf?includePhotos=true&includeScoreDetail=true
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "fileId": "file_170001",
    "fileName": "阳光花园一期4月份安全综合巡查报告.pdf",
    "fileSize": 2048576,
    "fileUrl": "https://file.example.com/download/file_170001",
    "previewUrl": "https://file.example.com/preview/file_170001",
    "expireTime": "2026-04-22 10:00:00"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. PDF异步生成，返回文件下载链接
  2. 下载链接有效期24小时
  3. PDF模板支持自定义（租户级别配置）

---

## 9. hazard-service（隐患整改）

### 9.1 隐患列表

- **URL**: `GET /api/v1/hazards`
- **描述**: 分页查询隐患列表，支持多条件筛选
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | String | 否 | 搜索关键词（隐患描述） |
| projectId | String | 否 | 项目ID |
| reportId | String | 否 | 报告ID |
| status | String | 否 | 隐患状态 |
| hazardLevel | String | 否 | 隐患等级：GENERAL/MAJOR |
| mainResponsibility | String | 否 | 主责岗位 |
| overdue | Boolean | 否 | 是否超期 |
| startDate | String | 否 | 创建开始日期 |
| endDate | String | 否 | 创建结束日期 |
| current | Integer | 否 | 当前页码 |
| size | Integer | 否 | 每页条数 |

- **请求示例**:
```
GET /api/v1/hazards?projectId=prj_500001&hazardLevel=MAJOR&overdue=true&current=1&size=20
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "hazardId": "hzd_180001",
        "hazardTitle": "未签订安全生产责任书",
        "projectId": "prj_500001",
        "projectName": "阳光花园住宅小区一期",
        "reportId": "rpt_150001",
        "hazardLevel": "MAJOR",
        "hazardLevelName": "重大隐患",
        "status": "RECTIFYING",
        "statusName": "整改中",
        "mainResponsibility": "项目经理",
        "assigneeName": "张三",
        "rectifyDeadline": "2026-05-02",
        "overdueDays": 0,
        "description": "未签订安全生产责任书",
        "rectifySuggestion": "立即组织各级人员签订安全生产责任书，明确安全职责",
        "regulation": "《建筑施工安全检查标准》JGJ59-2011 第3.1.1条",
        "createTime": "2026-04-26 10:00:00"
      }
    ],
    "total": 25,
    "size": 20,
    "current": 1,
    "pages": 2
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 9.2 隐患详情

- **URL**: `GET /api/v1/hazards/{hazardId}`
- **描述**: 获取隐患详细信息（含整改记录）
- **请求参数**: 路径参数 `hazardId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "hazardId": "hzd_180001",
    "hazardTitle": "未签订安全生产责任书",
    "projectId": "prj_500001",
    "projectName": "阳光花园住宅小区一期",
    "reportId": "rpt_150001",
    "checkItemId": "item_900003",
    "checkItemName": "安全生产责任制签订",
    "hazardLevel": "MAJOR",
    "hazardLevelName": "重大隐患",
    "status": "RECTIFYING",
    "statusName": "整改中",
    "description": "未签订安全生产责任书",
    "rectifySuggestion": "立即组织各级人员签订安全生产责任书，明确安全职责",
    "regulation": "《建筑施工安全检查标准》JGJ59-2011 第3.1.1条",
    "mainResponsibility": "项目经理",
    "subResponsibility": "安全总监",
    "source": "REPORT",
    "sourceName": "巡查报告自动生成",
    "assigneeId": "usr_100001",
    "assigneeName": "张三",
    "assignTime": "2026-04-26 10:30:00",
    "rectifyDeadline": "2026-05-02",
    "overdueDays": 0,
    "problemPhotos": [
      {
        "fileId": "file_160001",
        "fileUrl": "https://file.example.com/download/file_160001",
        "fileName": "问题照片1.jpg"
      }
    ],
    "rectifyRecords": [
      {
        "recordId": "rec_190001",
        "recordType": "RECTIFY_SUBMIT",
        "recordTypeName": "提交整改",
        "content": "已完成全部人员安全责任书签订",
        "photos": [
          {
            "fileId": "file_190001",
            "fileUrl": "https://file.example.com/download/file_190001",
            "fileName": "整改照片1.jpg"
          }
        ],
        "operatorName": "张三",
        "operateTime": "2026-04-28 14:00:00"
      }
    ],
    "createTime": "2026-04-26 10:00:00",
    "updateTime": "2026-04-28 14:00:00"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 9.3 创建隐患（手动）

- **URL**: `POST /api/v1/hazards`
- **描述**: 手动创建隐患（也可从巡查报告审核通过时自动生成）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| hazardTitle | String | 是 | 隐患标题 |
| projectId | String | 是 | 项目ID |
| description | String | 是 | 隐患描述 |
| hazardLevel | String | 是 | 隐患等级：GENERAL/MAJOR |
| rectifySuggestion | String | 否 | 整改建议 |
| rectifyDeadline | Integer | 否 | 整改期限（天） |
| regulation | String | 否 | 规范条文 |
| mainResponsibility | String | 否 | 主责岗位 |
| subResponsibility | String | 否 | 辅责岗位 |
| photoIds | List\<String\> | 否 | 问题照片文件ID列表 |
| reportId | String | 否 | 关联报告ID（自动生成时传入） |
| checkItemId | String | 否 | 关联检查项ID（自动生成时传入） |

- **请求示例**:
```json
{
  "hazardTitle": "临边防护缺失",
  "projectId": "prj_500001",
  "description": "12层楼板边缘未设置临边防护栏杆",
  "hazardLevel": "MAJOR",
  "rectifySuggestion": "立即在12层楼板边缘设置1.2m高防护栏杆，并挂设安全网",
  "rectifyDeadline": 1,
  "regulation": "《建筑施工高处作业安全技术规范》JGJ80-2016",
  "mainResponsibility": "施工班组长",
  "subResponsibility": "安全员",
  "photoIds": ["file_200001", "file_200002"]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "hazardId": "hzd_180010"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 手动创建的隐患初始状态为PENDING（待派发）
  2. 从巡查报告审核通过自动生成的隐患，自动带入问题描述/隐患等级/扣分/整改建议/整改期限/规范条文/主责/辅责
  3. 重大隐患自动触发通知

---

### 9.4 派发整改任务

- **URL**: `POST /api/v1/hazards/{hazardId}/assign`
- **描述**: 将隐患派发给指定整改责任人
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| assigneeId | String | 是 | 整改责任人ID |
| rectifyDeadline | String | 否 | 整改截止日期（yyyy-MM-dd），覆盖默认值 |
| assignRemark | String | 否 | 派发说明 |

- **请求示例**:
```json
{
  "assigneeId": "usr_100001",
  "rectifyDeadline": "2026-05-02",
  "assignRemark": "请在规定时间内完成整改，整改完成后提交证据"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 只有PENDING状态的隐患可以派发
  2. 派发后状态变为ASSIGNED
  3. 派发后通过通知服务提醒整改责任人
  4. 整改截止日期不可早于当前日期

---

### 9.5 提交整改证据

- **URL**: `POST /api/v1/hazards/{hazardId}/rectify`
- **描述**: 整改责任人提交整改证据
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| rectifyContent | String | 是 | 整改说明 |
| photoIds | List\<String\> | 是 | 整改照片文件ID列表（至少1张） |

- **请求示例**:
```json
{
  "rectifyContent": "已完成全部人员安全责任书签订，共计签订56份，详见附件照片",
  "photoIds": ["file_190001", "file_190002", "file_190003"]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 只有ASSIGNED或RETURNED状态的隐患可以提交整改
  2. 提交后状态变为REVIEWING（待复查）
  3. 至少上传1张整改照片
  4. 通过通知服务提醒复查人

---

### 9.6 复查验收通过

- **URL**: `POST /api/v1/hazards/{hazardId}/review-pass`
- **描述**: 复查验收通过
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| reviewRemark | String | 否 | 复查意见 |

- **请求示例**:
```json
{
  "reviewRemark": "经现场复查，整改到位，验收通过"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 只有REVIEWING状态的隐患可以复查
  2. 通过后状态变为PASSED，然后自动变为CLOSED
  3. 通过通知服务通知整改责任人

---

### 9.7 复查验收打回

- **URL**: `POST /api/v1/hazards/{hazardId}/review-reject`
- **描述**: 复查验收打回，要求重新整改
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| rejectReason | String | 是 | 打回原因 |

- **请求示例**:
```json
{
  "rejectReason": "经现场复查，仍有2名新进场工人未签订责任书，请补充整改"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 只有REVIEWING状态的隐患可以打回
  2. 打回后状态变为RETURNED，整改责任人需重新提交整改
  3. 打回次数记录在隐患信息中

---

### 9.8 超时自动提醒

- **URL**: `GET /api/v1/hazards/overdue-remind`
- **描述**: 获取超时未整改的隐患列表（定时任务调用，也可手动触发）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| projectId | String | 否 | 项目ID筛选 |

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "overdueCount": 5,
    "willOverdueCount": 3,
    "items": [
      {
        "hazardId": "hzd_180005",
        "hazardTitle": "临边防护缺失",
        "assigneeName": "张三",
        "rectifyDeadline": "2026-04-20",
        "overdueDays": 6,
        "status": "RECTIFYING",
        "urgency": "HIGH"
      }
    ]
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 系统每天定时（08:00）自动扫描超时隐患
  2. 超时1天：提醒整改责任人
  3. 超时3天：提醒整改责任人 + 项目安全员
  4. 超时7天：提醒整改责任人 + 项目安全员 + 项目负责人
  5. 重大隐患超时立即升级通知

---

## 10. file-service（文件服务）

### 10.1 上传文件

- **URL**: `POST /api/v1/files/upload`
- **描述**: 上传单个文件
- **请求参数**: `multipart/form-data`

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| file | File | 是 | 文件（支持jpg/jpeg/png/pdf/docx/xlsx） |
| bizType | String | 是 | 业务类型：INSPECT_PHOTO/HAZARD_PHOTO/REPORT_ATTACH/TEMPLATE_PHOTO/AVATAR |
| bizId | String | 否 | 业务ID（如报告ID、隐患ID） |

- **请求示例**:
```
POST /api/v1/files/upload
Content-Type: multipart/form-data

file: [二进制文件]
bizType: INSPECT_PHOTO
bizId: rpt_150001
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "fileId": "file_200001",
    "fileName": "IMG_20260425_001.jpg",
    "fileSize": 2048576,
    "fileType": "image/jpeg",
    "fileUrl": "https://file.example.com/download/file_200001",
    "previewUrl": "https://file.example.com/preview/file_200001",
    "thumbnailUrl": "https://file.example.com/thumbnail/file_200001",
    "uploadTime": "2026-04-25 10:00:00"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 单文件最大50MB
  2. 图片自动生成缩略图
  3. 文件按租户隔离存储（OSS路径包含租户ID）
  4. 支持的文件类型：jpg/jpeg/png/gif/pdf/docx/xlsx

---

### 10.2 批量上传文件

- **URL**: `POST /api/v1/files/upload-batch`
- **描述**: 批量上传文件（最多20个）
- **请求参数**: `multipart/form-data`

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| files | File[] | 是 | 文件列表（最多20个） |
| bizType | String | 是 | 业务类型 |
| bizId | String | 否 | 业务ID |

- **请求示例**:
```
POST /api/v1/files/upload-batch
Content-Type: multipart/form-data

files: [二进制文件1, 二进制文件2, 二进制文件3]
bizType: INSPECT_PHOTO
bizId: rpt_150001
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "successCount": 3,
    "failCount": 0,
    "files": [
      {
        "fileId": "file_200001",
        "fileName": "IMG_20260425_001.jpg",
        "fileSize": 2048576,
        "fileUrl": "https://file.example.com/download/file_200001",
        "thumbnailUrl": "https://file.example.com/thumbnail/file_200001"
      },
      {
        "fileId": "file_200002",
        "fileName": "IMG_20260425_002.jpg",
        "fileSize": 1536000,
        "fileUrl": "https://file.example.com/download/file_200002",
        "thumbnailUrl": "https://file.example.com/thumbnail/file_200002"
      },
      {
        "fileId": "file_200003",
        "fileName": "IMG_20260425_003.jpg",
        "fileSize": 3072000,
        "fileUrl": "https://file.example.com/download/file_200003",
        "thumbnailUrl": "https://file.example.com/thumbnail/file_200003"
      }
    ]
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 10.3 下载文件

- **URL**: `GET /api/v1/files/{fileId}/download`
- **描述**: 下载文件
- **请求参数**: 路径参数 `fileId`
- **响应**: 文件流（`application/octet-stream`）

---

### 10.4 预览文件

- **URL**: `GET /api/v1/files/{fileId}/preview`
- **描述**: 预览文件（图片直接展示，PDF在线预览）
- **请求参数**: 路径参数 `fileId`
- **响应**: 根据文件类型返回（图片返回`image/*`，PDF返回`application/pdf`）

---

### 10.5 删除文件

- **URL**: `DELETE /api/v1/files/{fileId}`
- **描述**: 删除文件（逻辑删除，物理文件延迟清理）
- **请求参数**: 路径参数 `fileId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

## 11. sync-service（APP离线同步）

### 11.1 拉取增量数据

- **URL**: `GET /api/v1/sync/pull`
- **描述**: APP端拉取增量数据（基于最后同步时间戳），支持离线场景下的数据同步
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| lastSyncTime | Long | 是 | 最后同步时间戳（毫秒） |
| dataTypes | String | 否 | 数据类型列表，逗号分隔（默认全部） |
| projectId | String | 否 | 项目ID筛选 |

**dataTypes 可选值**: INSPECT_SYSTEM / CHECK_ITEM / PROBLEM_TEMPLATE / PLAN / REPORT / HAZARD / USER / DICT

- **请求示例**:
```
GET /api/v1/sync/pull?lastSyncTime=1710000000000&dataTypes=INSPECT_SYSTEM,CHECK_ITEM,PROBLEM_TEMPLATE,PLAN&projectId=prj_500001
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "serverTime": 1710100000000,
    "hasMore": false,
    "changes": {
      "INSPECT_SYSTEM": {
        "updated": [
          {
            "id": "sys_800001",
            "version": 3,
            "data": {
              "systemId": "sys_800001",
              "systemName": "建筑施工安全巡查体系",
              "version": "V2.1"
            },
            "changeType": "UPDATE",
            "changeTime": 1710050000000
          }
        ],
        "deleted": ["sys_800005"]
      },
      "CHECK_ITEM": {
        "updated": [
          {
            "id": "item_900003",
            "version": 2,
            "data": {
              "itemId": "item_900003",
              "itemName": "安全生产责任制签订",
              "weight": 2.5
            },
            "changeType": "UPDATE",
            "changeTime": 1710060000000
          }
        ],
        "deleted": []
      },
      "PROBLEM_TEMPLATE": {
        "updated": [
          {
            "id": "tpl_100001",
            "version": 1,
            "data": {
              "templateId": "tpl_100001",
              "description": "未签订安全生产责任书",
              "hazardLevel": "MAJOR",
              "deductScore": 2.0,
              "rectifySuggestion": "立即组织各级人员签订安全生产责任书",
              "rectifyDeadline": 7,
              "regulation": "《建筑施工安全检查标准》JGJ59-2011 第3.1.1条",
              "mainResponsibility": "项目经理",
              "subResponsibility": "安全总监"
            },
            "changeType": "CREATE",
            "changeTime": 1710070000000
          }
        ],
        "deleted": []
      },
      "PLAN": {
        "updated": [
          {
            "id": "plan_140001",
            "version": 2,
            "data": {
              "planId": "plan_140001",
              "planName": "4月份安全综合巡查",
              "status": "IN_PROGRESS"
            },
            "changeType": "UPDATE",
            "changeTime": 1710080000000
          }
        ],
        "deleted": []
      }
    }
  },
  "timestamp": 1710100000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 基于时间戳增量同步，只返回 `lastSyncTime` 之后变更的数据
  2. 每次返回的数据量上限1000条，通过 `hasMore` 标识是否还有更多数据
  3. 每条数据包含版本号（version），用于冲突检测
  4. 删除数据通过 `deleted` 数组返回（只包含ID）

---

### 11.2 推送离线操作数据

- **URL**: `POST /api/v1/sync/push`
- **描述**: APP端将离线期间的操作数据推送到服务端
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| operations | List\<Object\> | 是 | 离线操作列表 |

**operations 内部结构**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| operationType | String | 是 | 操作类型：CREATE/UPDATE/DELETE |
| dataType | String | 是 | 数据类型：REPORT_CHECK_RESULT/HAZARD_RECTIFY 等 |
| entityId | String | 是 | 实体ID（客户端生成的临时ID或服务端ID） |
| data | Object | 是 | 操作数据 |
| clientTimestamp | Long | 是 | 客户端操作时间戳 |
| baseVersion | Integer | 否 | 基础版本号（用于冲突检测） |

- **请求示例**:
```json
{
  "operations": [
    {
      "operationType": "UPDATE",
      "dataType": "REPORT_CHECK_RESULT",
      "entityId": "rpt_150001",
      "data": {
        "reportId": "rpt_150001",
        "results": [
          {
            "itemId": "item_900003",
            "checkStatus": "PROBLEM",
            "problemTemplateId": "tpl_100001",
            "photoIds": ["file_160001"],
            "remark": "现场检查发现3人未签订责任书"
          }
        ]
      },
      "clientTimestamp": 1710090000000,
      "baseVersion": 5
    },
    {
      "operationType": "CREATE",
      "dataType": "HAZARD_RECTIFY",
      "entityId": "temp_hzd_001",
      "data": {
        "hazardId": "hzd_180001",
        "rectifyContent": "已完成整改",
        "photoIds": ["file_190001"]
      },
      "clientTimestamp": 1710095000000,
      "baseVersion": null
    }
  ]
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "successCount": 2,
    "conflictCount": 0,
    "results": [
      {
        "clientEntityId": "rpt_150001",
        "serverEntityId": "rpt_150001",
        "status": "SUCCESS",
        "currentVersion": 6
      },
      {
        "clientEntityId": "temp_hzd_001",
        "serverEntityId": "hzd_180001",
        "status": "SUCCESS",
        "currentVersion": 1
      }
    ]
  },
  "timestamp": 1710100000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 服务端按操作时间戳顺序处理
  2. 通过 `baseVersion` 进行乐观锁冲突检测
  3. 客户端临时ID（temp_开头）在服务端映射为正式ID

---

### 11.3 冲突解决

- **URL**: `POST /api/v1/sync/resolve-conflict`
- **描述**: 解决数据冲突（当推送数据与服务端数据版本不一致时）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| entityId | String | 是 | 冲突实体ID |
| dataType | String | 是 | 数据类型 |
| resolveStrategy | String | 是 | 解决策略：CLIENT_WIN(客户端优先)/SERVER_WIN(服务端优先)/MERGE(合并) |
| clientData | Object | 否 | 客户端数据（CLIENT_WIN或MERGE时传入） |

- **请求示例**:
```json
{
  "entityId": "rpt_150001",
  "dataType": "REPORT_CHECK_RESULT",
  "resolveStrategy": "CLIENT_WIN",
  "clientData": {
    "reportId": "rpt_150001",
    "results": [
      {
        "itemId": "item_900003",
        "checkStatus": "PROBLEM",
        "problemTemplateId": "tpl_100001",
        "photoIds": ["file_160001"],
        "remark": "现场检查发现3人未签订责任书"
      }
    ]
  }
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "entityId": "rpt_150001",
    "currentVersion": 7,
    "resolved": true
  },
  "timestamp": 1710100000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. CLIENT_WIN：以客户端数据为准覆盖服务端
  2. SERVER_WIN：以服务端数据为准，客户端丢弃
  3. MERGE：智能合并（仅适用于部分数据类型，如检查结果可按itemId合并）

---

## 12. stats-service（统计报表）

### 12.1 驾驶舱概览数据

- **URL**: `GET /api/v1/stats/dashboard`
- **描述**: 获取驾驶舱首页概览数据
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| projectId | String | 否 | 项目ID（不传则返回全部项目汇总） |
| period | String | 否 | 统计周期：TODAY/WEEK/MONTH/QUARTER/YEAR，默认MONTH |

- **请求示例**:
```
GET /api/v1/stats/dashboard?projectId=prj_500001&period=MONTH
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "overview": {
      "projectCount": 8,
      "activeProjectCount": 6,
      "totalInspectCount": 45,
      "monthInspectCount": 12,
      "totalHazardCount": 156,
      "unresolvedHazardCount": 23,
      "overdueHazardCount": 5,
      "avgScore": 82.5,
      "scoreTrend": "UP",
      "hazardRectifyRate": 85.2
    },
    "scoreDistribution": {
      "A": 3,
      "B": 8,
      "C": 4,
      "D": 1
    },
    "hazardLevelDistribution": {
      "MAJOR": 12,
      "GENERAL": 144
    },
    "topProblemItems": [
      { "itemName": "扬尘治理", "count": 15 },
      { "itemName": "临时用电", "count": 12 },
      { "itemName": "临边防护", "count": 10 }
    ]
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 12.2 评分趋势统计

- **URL**: `GET /api/v1/stats/score-trend`
- **描述**: 获取评分趋势数据（折线图）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| projectId | String | 否 | 项目ID |
| startDate | String | 是 | 开始日期（yyyy-MM-dd） |
| endDate | String | 是 | 结束日期（yyyy-MM-dd） |
| granularity | String | 否 | 粒度：DAY/WEEK/MONTH，默认MONTH |

- **请求示例**:
```
GET /api/v1/stats/score-trend?projectId=prj_500001&startDate=2026-01-01&endDate=2026-04-30&granularity=MONTH
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      { "date": "2026-01", "avgScore": 78.5, "maxScore": 92.0, "minScore": 65.0, "count": 3 },
      { "date": "2026-02", "avgScore": 81.2, "maxScore": 95.0, "minScore": 70.0, "count": 4 },
      { "date": "2026-03", "avgScore": 84.0, "maxScore": 93.5, "minScore": 72.0, "count": 3 },
      { "date": "2026-04", "avgScore": 86.5, "maxScore": 96.0, "minScore": 75.0, "count": 2 }
    ]
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 12.3 隐患统计

- **URL**: `GET /api/v1/stats/hazard-stats`
- **描述**: 获取隐患多维度统计数据
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| projectId | String | 否 | 项目ID |
| startDate | String | 否 | 开始日期 |
| endDate | String | 否 | 结束日期 |
| groupBy | String | 否 | 分组维度：PROJECT/HAZARD_LEVEL/RESPONSIBILITY/TIME，默认PROJECT |

- **请求示例**:
```
GET /api/v1/stats/hazard-stats?startDate=2026-01-01&endDate=2026-04-30&groupBy=HAZARD_LEVEL
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total": 156,
    "resolved": 133,
    "unresolved": 23,
    "rectifyRate": 85.2,
    "avgRectifyDays": 4.5,
    "groups": [
      { "name": "重大隐患", "count": 12, "resolved": 8, "unresolved": 4 },
      { "name": "一般隐患", "count": 144, "resolved": 125, "unresolved": 19 }
    ]
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

## 13. ai-service（AI智能研判）

### 13.1 AI辅助生成报告摘要

- **URL**: `POST /api/v1/ai/generate-summary`
- **描述**: 基于巡查报告数据，AI自动生成报告摘要和改进建议
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| reportId | String | 是 | 报告ID |
| generateType | String | 是 | 生成类型：SUMMARY(摘要)/SUGGESTION(改进建议)/RISK_ANALYSIS(风险分析) |

- **请求示例**:
```json
{
  "reportId": "rpt_150001",
  "generateType": "SUMMARY"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "taskId": "ai_task_001",
    "status": "PROCESSING",
    "estimatedTime": 5
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. AI生成为异步任务，返回任务ID
  2. 生成完成后通过通知服务提醒用户
  3. AI结果存储在MongoDB中，关联报告ID

---

### 13.2 获取AI生成结果

- **URL**: `GET /api/v1/ai/tasks/{taskId}/result`
- **描述**: 获取AI生成任务的结果
- **请求参数**: 路径参数 `taskId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "taskId": "ai_task_001",
    "status": "COMPLETED",
    "generateType": "SUMMARY",
    "result": {
      "summary": "本次巡查发现安全管理方面整体良好，但在文明施工扬尘治理和临时用电管理方面存在明显不足。安全管理行为得分52.5/60，现场实体得分36.0/40。共发现18项问题，其中重大隐患3项。建议重点关注扬尘治理和临时用电的整改落实。",
      "suggestions": [
        "加强扬尘治理设施日常维护，确保喷淋系统正常运行",
        "完善临时用电三级配电二级保护体系",
        "加强新进场工人的安全教育培训"
      ],
      "riskAnalysis": "B区深基坑监测数据显示位移量接近预警值，建议加密监测频率并做好应急预案"
    },
    "createTime": "2026-04-25 17:00:00",
    "completeTime": "2026-04-25 17:00:05"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

## 14. notify-service（通知服务）

### 14.1 发送通知

- **URL**: `POST /api/v1/notifications/send`
- **描述**: 发送通知（内部服务调用，也支持手动发送）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| userIds | List\<String\> | 是 | 接收人ID列表 |
| title | String | 是 | 通知标题 |
| content | String | 是 | 通知内容 |
| notifyType | String | 是 | 通知类型：SYSTEM/BUSINESS/REMINDER |
| channel | String | 是 | 通道：APP_PUSH/SMS/EMAIL/IN_APP |
| bizType | String | 否 | 业务类型 |
| bizId | String | 否 | 业务ID |

- **请求示例**:
```json
{
  "userIds": ["usr_100001"],
  "title": "隐患整改提醒",
  "content": "您有1条隐患整改任务即将到期，请及时处理",
  "notifyType": "REMINDER",
  "channel": "APP_PUSH",
  "bizType": "HAZARD",
  "bizId": "hzd_180001"
}
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "notificationId": "ntf_001"
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 14.2 通知列表

- **URL**: `GET /api/v1/notifications`
- **描述**: 获取当前用户的通知列表
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| isRead | Boolean | 否 | 是否已读 |
| current | Integer | 否 | 当前页码 |
| size | Integer | 否 | 每页条数 |

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "notificationId": "ntf_001",
        "title": "隐患整改提醒",
        "content": "您有1条隐患整改任务即将到期",
        "notifyType": "REMINDER",
        "isRead": false,
        "bizType": "HAZARD",
        "bizId": "hzd_180001",
        "createTime": "2026-04-25 08:00:00"
      }
    ],
    "total": 15,
    "size": 20,
    "current": 1,
    "pages": 1
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 14.3 标记通知已读

- **URL**: `PUT /api/v1/notifications/{notificationId}/read`
- **描述**: 标记通知为已读
- **请求参数**: 路径参数 `notificationId`

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": null,
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

### 14.4 未读通知数量

- **URL**: `GET /api/v1/notifications/unread-count`
- **描述**: 获取当前用户未读通知数量
- **请求参数**: 无

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "unreadCount": 5
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

---

## 15. weather-service（气象对接）

### 15.1 获取天气信息

- **URL**: `GET /api/v1/weather`
- **描述**: 获取指定位置的天气信息（对接第三方气象API）
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| longitude | Double | 是 | 经度 |
| latitude | Double | 是 | 纬度 |
| days | Integer | 否 | 预报天数，默认3，最大7 |

- **请求示例**:
```
GET /api/v1/weather?longitude=116.468298&latitude=39.915168&days=3
```

- **响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "location": "北京市朝阳区",
    "current": {
      "temperature": 22,
      "weather": "晴",
      "windDirection": "东南风",
      "windScale": 3,
      "humidity": 45,
      "updateTime": "2026-04-25 14:00:00"
    },
    "forecast": [
      {
        "date": "2026-04-25",
        "dayWeather": "晴",
        "nightWeather": "多云",
        "tempHigh": 25,
        "tempLow": 14,
        "windDirection": "东南风",
        "windScale": "3-4"
      },
      {
        "date": "2026-04-26",
        "dayWeather": "多云",
        "nightWeather": "小雨",
        "tempHigh": 23,
        "tempLow": 13,
        "windDirection": "北风",
        "windScale": "2-3"
      }
    ],
    "safetyAlerts": [
      {
        "type": "RAIN",
        "level": "YELLOW",
        "title": "暴雨黄色预警",
        "description": "预计26日夜间有大到暴雨，请做好防汛准备",
        "suggestion": "暂停露天高处作业，加固临时设施"
      }
    ]
  },
  "timestamp": 1710000000000,
  "traceId": "trace-abc123"
}
```

- **业务规则**:
  1. 天气数据缓存1小时
  2. 安全预警自动推送至相关项目负责人
  3. 恶劣天气（大雨、大风等）自动建议暂停巡查计划

---

> 文档结束。共计覆盖 15 个微服务，包含 100+ 个API接口定义。