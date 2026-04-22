# AI智能研判技术架构设计

> 版本：v1.0
> 日期：2026-04-21
> 适用系统：安全管理巡查业务系统（SaaS多租户）

---

## 目录

1. [系统概述](#1-系统概述)
2. [整体技术架构设计](#2-整体技术架构设计)
3. [大模型选型方案](#3-大模型选型方案)
4. [数据层设计](#4-数据层设计)
5. [AI能力层设计](#5-ai能力层设计)
6. [交互层设计](#6-交互层设计)
7. [数据溯源方案设计](#7-数据溯源方案设计)
8. [知识库管理方案](#8-知识库管理方案)
9. [诊治报告自动生成方案](#9-诊治报告自动生成方案)
10. [API设计](#10-api设计)
11. [性能与成本优化](#11-性能与成本优化)
12. [安全与隐私设计](#12-安全与隐私设计)
13. [部署架构](#13-部署架构)
14. [附录](#14-附录)

---

## 1. 系统概述

### 1.1 系统背景

安全管理巡查业务系统是一套面向建筑施工安全管理领域的SaaS多租户平台，覆盖项目巡查、隐患诊治、安全评估等核心业务。系统当前管理数千个工程项目，积累了海量的巡查数据、隐患数据、评分数据和诊治报告数据。

为提升业务智能化水平，系统需要引入AI智能研判能力，实现从"数据记录"到"智能决策"的跨越。

### 1.2 设计目标

| 目标维度 | 具体要求 |
|---------|---------|
| 智能化 | 四大AI助理协同工作，覆盖数据查询、分析洞察、方案推荐、知识问答 |
| 可信性 | AI回答支持数据溯源，可跳转至原始数据/报表 |
| 实用性 | AI直接输出，无需人工复核；方案分层展示（方向建议+操作清单） |
| 经济性 | RAG+知识图谱架构节省Token消耗，降低大模型调用成本 |
| 安全性 | 多租户数据严格隔离，知识库按租户独立管理 |

### 1.3 AI四大助理能力总览

```
┌─────────────────────────────────────────────────────────┐
│                    AI智能研判平台                         │
├──────────┬──────────┬──────────┬────────────────────────┤
│ AI数据助理 │ AI分析助理 │ AI方案助理 │     AI知识助理         │
├──────────┼──────────┼──────────┼────────────────────────┤
│ 自然语言   │ 趋势分析   │ 历史案例   │ 安全规范知识问答       │
│ 数据对话   │ 项目对比   │ 关联匹配   │ （JGJ59等法规）       │
│           │ 风险预测   │ 规范条文   │                      │
│           │ 自动报告   │ 整改措施   │                      │
└──────────┴──────────┴──────────┴────────────────────────┘
```

---

## 2. 整体技术架构设计

### 2.1 架构总览

系统采用分层架构设计，自下而上分为：数据层、知识层、AI能力层、业务服务层、交互层。

```
┌──────────────────────────────────────────────────────────────────┐
│                         交互层 (Presentation)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────────┐  │
│  │  PC端悬浮窗口  │  │  APP端AI入口  │  │  诊治报告编辑器(内嵌)  │  │
│  └──────┬───────┘  └──────┬───────┘  └───────────┬───────────┘  │
├─────────┼─────────────────┼──────────────────────┼──────────────┤
│         │          业务服务层 (Business Service)  │              │
│  ┌──────┴─────────────────┴──────────────────────┴───────────┐  │
│  │              API Gateway / BFF Layer                       │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌────────────────┐  │  │
│  │  │会话管理  │ │上下文管理│ │溯源管理  │ │ 权限与租户管理   │  │  │
│  │  └─────────┘ └─────────┘ └─────────┘ └────────────────┘  │  │
│  └──────────────────────────┬───────────────────────────────┘  │
├─────────────────────────────┼──────────────────────────────────┤
│                      AI能力层 (AI Engine)                       │
│  ┌──────────────────────────┴───────────────────────────────┐  │
│  │                    Agent 编排引擎                         │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────┐  │  │
│  │  │ 意图识别  │ │ 查询构建  │ │ 分析推理  │ │ 方案生成    │  │  │
│  │  │ Agent    │ │ Agent    │ │ Agent    │ │ Agent      │  │  │
│  │  └──────────┘ └──────────┘ └──────────┘ └────────────┘  │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐                 │  │
│  │  │ 报告生成  │ │ 知识问答  │ │ 溯源标注  │                 │  │
│  │  │ Agent    │ │ Agent    │ │ Agent    │                 │  │
│  │  └──────────┘ └──────────┘ └──────────┘                 │  │
│  └──────────────────────────┬───────────────────────────────┘  │
├─────────────────────────────┼──────────────────────────────────┤
│                        知识层 (Knowledge)                       │
│  ┌─────────────┐  ┌────────┴────────┐  ┌──────────────────┐   │
│  │  RAG 检索    │  │  知识图谱引擎    │  │  Prompt 模板库    │   │
│  │  向量检索    │  │  实体/关系推理    │  │  Few-shot 示例库  │   │
│  │  混合排序    │  │  图谱遍历查询    │  │                   │   │
│  └──────┬──────┘  └────────┬────────┘  └──────────────────┘   │
├─────────┼──────────────────┼──────────────────────────────────┤
│                        数据层 (Data)                            │
│  ┌──────┴──────────────────┴───────────────────────────────┐  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────┐  │  │
│  │  │ 业务数据库 │ │ 向量数据库 │ │ 图数据库  │ │ 对象存储    │  │  │
│  │  │ (MySQL/  │ │(Milvus/  │ │(Neo4j/   │ │(MinIO/     │  │  │
│  │  │ PG)      │ │ Qdrant)  │ │ Nebula)  │ │ OSS)       │  │  │
│  │  └──────────┘ └──────────┘ └──────────┘ └────────────┘  │  │
│  └─────────────────────────────────────────────────────────┘  │
├────────────────────────────────────────────────────────────────┤
│                    外部服务 (External)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐  │
│  │ 云端大模型API  │  │ Embedding API │  │  系统数据同步服务    │  │
│  └──────────────┘  └──────────────┘  └────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

### 2.2 核心设计原则

1. **Agent化设计**：每个AI助理对应一组Agent，通过编排引擎协调调用，支持多轮对话和工具调用（Function Calling）。
2. **RAG+知识图谱双引擎**：RAG负责非结构化知识的语义检索，知识图谱负责结构化知识的精确推理，两者互补。
3. **数据溯源贯穿全链路**：从数据查询到AI回答，每个结论都携带溯源信息，确保可追溯、可验证。
4. **多租户隔离**：数据层、知识层、AI能力层均实现租户级别的逻辑隔离，确保数据安全。
5. **渐进式智能化**：AI直接输出，无需人工复核，但保留人工审核修改机制（如诊治报告）。

### 2.3 技术栈选型

| 层次 | 技术选型 | 说明 |
|------|---------|------|
| 大模型 | DeepSeek-V3 / Qwen-Max / GLM-4 | 云端API调用，支持Function Calling |
| Embedding | BGE-M3 / text2vec-large-chinese | 中文语义向量模型 |
| 向量数据库 | Milvus 2.x | 支持多租户、混合检索 |
| 图数据库 | Neo4j / NebulaGraph | 知识图谱存储与推理 |
| 业务数据库 | MySQL 8.0 / PostgreSQL | 现有业务数据存储 |
| 缓存 | Redis | 会话缓存、上下文缓存 |
| 消息队列 | RabbitMQ / Kafka | 异步任务（报告生成等） |
| 对象存储 | MinIO / 阿里云OSS | 文档、报告文件存储 |
| Agent框架 | LangChain / 自研编排引擎 | Agent编排与工具调用 |
| 前端 | Vue 3 + TypeScript | PC端与移动端 |

---

## 3. 大模型选型方案

### 3.1 选型评估维度

| 评估维度 | 权重 | 说明 |
|---------|------|------|
| 中文理解能力 | 25% | 安全管理领域专业术语理解准确度 |
| 长文本处理 | 20% | 报告生成、长上下文对话能力 |
| Function Calling | 20% | 工具调用稳定性与准确率 |
| 推理能力 | 15% | 数据分析、方案推理质量 |
| API成本 | 10% | Token单价与并发限制 |
| 响应延迟 | 10% | 首 Token 延迟与流式输出支持 |

### 3.2 推荐方案

**主模型：DeepSeek-V3**

- 中文理解能力突出，安全管理领域术语表现优秀
- 支持 128K 上下文窗口，满足长报告生成需求
- Function Calling 能力成熟，工具调用稳定
- API成本较低，适合大规模SaaS场景
- 支持流式输出（SSE），用户体验好

**备选模型：Qwen-Max / GLM-4**

- 作为主模型的降级备选，通过模型路由实现故障切换
- 可根据不同任务类型路由到最适合的模型（如知识问答用Qwen-Max，报告生成用DeepSeek-V3）

### 3.3 模型调用策略

```
用户请求
    │
    ├── 意图识别（轻量模型 / 小参数模型）
    │
    ├── 知识问答（Qwen-Max，中文理解强）
    │
    ├── 数据查询与分析（DeepSeek-V3，推理能力强）
    │
    ├── 方案生成（DeepSeek-V3，长文本输出稳定）
    │
    └── 报告生成（DeepSeek-V3，128K上下文）
```

### 3.4 Prompt工程规范

```yaml
Prompt结构:
  system_prompt: |
    你是安全管理巡查系统的AI智能研判助手。
    当前租户：{tenant_name}
    当前项目：{project_name}
    当前用户角色：{user_role}

    回答规范：
    1. 基于系统数据回答，不编造信息
    2. 数据引用需标注溯源标记 [source:id]
    3. 方案建议分层输出：先给方向性建议，再给具体操作步骤
    4. 涉及安全规范时引用具体条文编号

  context_block: |
    ## 项目上下文
    {project_context}

    ## 相关知识
    {rag_results}

    ## 历史案例
    {similar_cases}

  user_query: "{user_input}"
```

---

## 4. 数据层设计

### 4.1 数据接入架构

```
┌─────────────────────────────────────────────────────────────┐
│                      数据接入层                               │
├──────────┬──────────┬──────────┬──────────┬────────────────┤
│ 项目数据  │ 巡查数据  │ 隐患数据  │ 体系数据  │   用户数据      │
│          │          │          │          │                │
│ 项目名称  │ 诊治计划  │ 问题描述  │ 检查项树  │ 角色权限        │
│ 项目状态  │ 诊治报告  │ 隐患等级  │ 评分规则  │ 单位组织        │
│ 参建单位  │ 评分明细  │ 整改状态  │ 权重配置  │ 操作日志        │
│ 地理位置  │ 巡查记录  │ 整改期限  │ 检查标准  │                │
└────┬─────┴────┬─────┴────┬─────┴────┬─────┴───────┬────────┘
     │          │          │          │             │
     └──────────┴──────────┴──────────┴─────────────┘
                            │
                    ┌───────┴───────┐
                    │  ETL / CDC    │
                    │  数据同步管道   │
                    └───────┬───────┘
                            │
              ┌─────────────┼─────────────┐
              │             │             │
        ┌─────┴─────┐ ┌────┴────┐ ┌─────┴─────┐
        │ 业务数据库  │ │向量数据库│ │  图数据库  │
        │ (MySQL/PG)│ │(Milvus) │ │ (Neo4j)  │
        └───────────┘ └─────────┘ └───────────┘
```

### 4.2 数据向量化方案

#### 4.2.1 向量化对象与策略

| 数据类型 | 向量化策略 | 分块方式 | 更新频率 |
|---------|-----------|---------|---------|
| 安全规范文档 | 全文向量化 + 语义分块 | 按章节/条文分块（500-1000 tokens） | 文档变更时 |
| 诊治报告 | 结构化摘要向量化 | 按报告段落分块 | 报告生成/更新时 |
| 隐患描述 | 原文向量化 + 标签增强 | 单条隐患为一个chunk | 实时 |
| 检查项/评分规则 | 结构化文本向量化 | 按检查项分组分块 | 规则变更时 |
| 历史案例 | 案例摘要向量化 | 整个案例为一个chunk | 案例归档时 |
| 用户上传文档 | 全文向量化 | 按段落/章节分块 | 上传时 |

#### 4.2.2 Embedding模型配置

```yaml
embedding:
  model: "BAAI/bge-m3"
  dimension: 1024
  batch_size: 64
  max_length: 8192
  # 针对不同数据类型使用不同的前缀增强检索精度
  query_prefix: "查询："
  knowledge_prefix: "知识："
  hazard_prefix: "隐患："
  regulation_prefix: "规范："
  case_prefix: "案例："
```

#### 4.2.3 向量索引设计

```sql
-- Milvus Collection 设计示例：安全规范知识库
Collection: safety_regulations
├── Fields:
│   ├── id (VARCHAR, Primary Key)
│   ├── tenant_id (VARCHAR)          -- 租户隔离
│   ├── embedding (FLOAT_VECTOR, dim=1024)  -- 向量字段
│   ├── regulation_code (VARCHAR)    -- 规范编号（如JGJ59-2011）
│   ├── chapter (VARCHAR)            -- 章节路径
│   ├── content (VARCHAR)            -- 原文内容
│   ├── metadata (JSON)              -- 扩展元数据
│   └── created_at (INT64)
├── Index:
│   └── IVF_SQ8 (nlist=1024, nprobe=32)
└── Partition:
    └── 按 tenant_id 分区
```

### 4.3 数据同步机制

```
业务数据库                    AI数据层
    │                          │
    │  ┌──────────────────┐    │
    │  │   CDC 监听        │    │
    │  │  (Debezium/      │    │
    │  │   Canal)         │    │
    │  └───────┬──────────┘    │
    │          │               │
    │    数据变更事件            │
    │          │               │
    │  ┌───────┴──────────┐    │
    │  │  消息队列          │    │
    │  │  (Kafka/RabbitMQ) │    │
    │  └───────┬──────────┘    │
    │          │               │
    │    ┌─────┴─────┐         │
    │    │ 消费者处理  │         │
    │    └─────┬─────┘         │
    │          │               │
    │    ┌─────┴─────────────────────────────┐
    │    │        数据处理管道                 │
    │    │  ┌─────────┐  ┌────────────────┐  │
    │    │  │文本提取  │→│ Embedding向量化 │  │
    │    │  └─────────┘  └───────┬────────┘  │
    │    │                       │           │
    │    │  ┌─────────┐  ┌───────┴────────┐  │
    │    │  │实体抽取  │→│ 知识图谱更新    │  │
    │    │  └─────────┘  └────────────────┘  │
    │    └───────────────────────────────────┘
```

---

## 5. AI能力层设计

### 5.1 Agent编排引擎

#### 5.1.1 整体编排流程

```
用户输入
    │
    ▼
┌─────────────┐
│  上下文加载   │ ← 项目上下文、租户信息、用户角色、历史对话
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  意图识别     │ ← 分类：数据查询 / 分析洞察 / 方案推荐 / 知识问答 / 报告生成
└──────┬──────┘
       │
       ├─── 数据查询 ──────→ AI数据助理 Agent
       │
       ├─── 分析洞察 ──────→ AI分析助理 Agent
       │
       ├─── 方案推荐 ──────→ AI方案助理 Agent
       │
       ├─── 知识问答 ──────→ AI知识助理 Agent
       │
       └─── 报告生成 ──────→ 报告生成 Agent
       │
       ▼
┌─────────────┐
│  溯源标注     │ ← 为回答中的数据引用添加溯源标记
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  输出格式化   │ ← 按模板格式化输出（含分层展示、溯源链接）
└──────┬──────┘
       │
       ▼
    返回用户
```

#### 5.1.2 Agent定义

```yaml
agents:
  # 意图识别Agent
  intent_recognition:
    role: "意图分类器"
    model: "deepseek-v3"
    tools: []
    description: |
      识别用户意图并路由到对应Agent。
      意图类别：
      - data_query: 数据查询（如"本月隐患数量"）
      - analysis: 分析洞察（如"趋势分析"、"风险预测"）
      - recommendation: 方案推荐（如"整改建议"）
      - knowledge_qa: 知识问答（如"JGJ59规定"）
      - report_generation: 报告生成（如"生成诊治报告"）
      - general_chat: 通用对话

  # AI数据助理
  data_assistant:
    role: "AI数据助理"
    model: "deepseek-v3"
    tools:
      - query_project_data       # 查询项目数据
      - query_inspection_data    # 查询巡查数据
      - query_hazard_data        # 查询隐患数据
      - query_score_data         # 查询评分数据
      - query_user_data          # 查询用户数据
    description: |
      通过自然语言对话查询业务数据。
      将用户问题转换为SQL查询，执行并返回结果。
      支持跨表关联查询、聚合统计、条件筛选。

  # AI分析助理
  analysis_assistant:
    role: "AI分析助理"
    model: "deepseek-v3"
    tools:
      - query_project_data
      - query_inspection_data
      - query_hazard_data
      - query_score_data
      - generate_chart_data      # 生成图表数据
      - trend_analysis           # 趋势分析
      - project_comparison       # 项目对比分析
      - risk_prediction          # 风险预测
    description: |
      智能数据统计与洞察生成。
      支持趋势分析、项目对比、风险预测、自动报告。

  # AI方案助理
  recommendation_assistant:
    role: "AI方案助理"
    model: "deepseek-v3"
    tools:
      - search_similar_cases     # 检索相似历史案例
      - search_regulations       # 检索匹配规范条文
      - query_knowledge_graph    # 知识图谱查询
      - search_hazard_solutions  # 检索隐患整改方案
    description: |
      智能方案推荐。
      关联历史案例、匹配规范条文、推荐整改措施。
      输出分层：方向性建议 + 具体操作步骤和清单。

  # AI知识助理
  knowledge_assistant:
    role: "AI知识助理"
    model: "qwen-max"
    tools:
      - rag_search               # RAG知识检索
      - knowledge_graph_query    # 知识图谱查询
    description: |
      安全规范知识问答。
      内置JGJ59等法规标准，支持语义检索和精确条文定位。

  # 报告生成Agent
  report_generator:
    role: "诊治报告生成器"
    model: "deepseek-v3"
    tools:
      - query_inspection_data
      - query_hazard_data
      - query_score_data
      - search_regulations
      - search_similar_cases
      - generate_report_template  # 生成报告模板
    description: |
      自动生成诊治报告初稿。
      基于巡查数据、隐患数据、评分数据生成结构化报告。
      报告包含：项目概况、检查情况、隐患清单、评分分析、整改建议。
```

### 5.2 意图识别模块

#### 5.2.1 意图分类体系

```yaml
intent_taxonomy:
  data_query:
    sub_intents:
      - hazard_count: "隐患数量查询"
      - project_list: "项目列表查询"
      - score_query: "评分查询"
      - inspection_status: "巡查状态查询"
    examples:
      - "本月哪些项目隐患最多？"
      - "A项目的最新评分是多少？"
      - "本周新增了多少条隐患？"

  analysis:
    sub_intents:
      - trend_analysis: "趋势分析"
      - project_comparison: "项目对比"
      - risk_prediction: "风险预测"
      - auto_report: "自动报告"
    examples:
      - "分析一下最近三个月的隐患趋势"
      - "对比这几个项目的安全评分"
      - "预测下月可能的高风险项目"

  recommendation:
    sub_intents:
      - rectification_plan: "整改方案推荐"
      - improvement_suggestion: "改进建议"
      - case_reference: "案例参考"
    examples:
      - "这个脚手架隐患怎么整改？"
      - "给A项目推荐一个安全管理改进方案"
      - "有没有类似的整改案例可以参考？"

  knowledge_qa:
    sub_intents:
      - regulation_query: "规范条文查询"
      - standard_interpretation: "标准解读"
      - compliance_check: "合规性检查"
    examples:
      - "JGJ59对高处作业有什么要求？"
      - "安全网搭设的规范标准是什么？"
      - "这个做法符不符合安全规范？"

  report_generation:
    sub_intents:
      - diagnosis_report: "诊治报告生成"
      - inspection_summary: "巡查总结生成"
    examples:
      - "帮我生成A项目的诊治报告"
      - "生成本次巡查的总结报告"
```

#### 5.2.2 意图识别实现

```python
# 意图识别Prompt示例
INTENT_PROMPT = """
你是一个意图分类器，请将用户输入分类到以下意图之一：

意图列表：
1. data_query - 数据查询：查询具体数据（数量、列表、状态等）
2. analysis - 分析洞察：需要统计分析、趋势分析、对比分析等
3. recommendation - 方案推荐：需要整改方案、改进建议、案例参考
4. knowledge_qa - 知识问答：查询安全规范、标准、法规条文
5. report_generation - 报告生成：生成诊治报告或巡查总结
6. general_chat - 通用对话：闲聊、系统使用帮助等

当前项目上下文：{project_context}

用户输入：{user_input}

请以JSON格式返回：
{
  "intent": "意图名称",
  "sub_intent": "子意图名称",
  "confidence": 0.95,
  "entities": {
    "project": "项目名称（如有）",
    "time_range": "时间范围（如有）",
    "hazard_type": "隐患类型（如有）"
  }
}
"""
```

### 5.3 数据查询构建模块

#### 5.3.1 Text-to-SQL流程

```
用户问题
    │
    ▼
┌──────────────┐
│ 实体识别      │ ← 识别项目名、时间范围、隐患类型等实体
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Schema映射    │ ← 将实体映射到数据库表、字段
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ SQL生成      │ ← 大模型生成SQL语句
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ SQL校验      │ ← 语法校验 + 安全校验（防注入、租户隔离）
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ 执行查询      │ ← 执行SQL并获取结果
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ 结果解读      │ ← 大模型将查询结果转换为自然语言回答
└──────────────┘
```

#### 5.3.2 Schema映射表

```yaml
# 为大模型提供的数据库Schema描述
schema_mapping:
  projects:
    description: "项目信息表"
    fields:
      id: "项目ID"
      name: "项目名称"
      status: "项目状态"
      construction_unit: "施工单位"
      location: "项目地址"
      start_date: "开工日期"

  hazards:
    description: "隐患数据表"
    fields:
      id: "隐患ID"
      project_id: "所属项目ID"
      description: "问题描述"
      level: "隐患等级（重大/较大/一般/轻微）"
      status: "整改状态（待整改/整改中/已整改/已验收）"
      category: "隐患分类"
      discovered_at: "发现日期"
      deadline: "整改期限"

  inspections:
    description: "巡查/诊治记录表"
    fields:
      id: "巡查ID"
      project_id: "所属项目ID"
      type: "巡查类型（定期/专项/突击）"
      inspector_id: "检查人员ID"
      score: "综合评分"
      conducted_at: "巡查日期"

  inspection_items:
    description: "检查项评分明细表"
    fields:
      id: "明细ID"
      inspection_id: "所属巡查ID"
      check_item_id: "检查项ID"
      score: "评分"
      deduction: "扣分"
      remark: "备注"
```

### 5.4 分析推理模块

#### 5.4.1 分析能力矩阵

| 分析类型 | 输入 | 输出 | 实现方式 |
|---------|------|------|---------|
| 趋势分析 | 时间序列数据 | 趋势图表 + 文字解读 | SQL聚合 + 大模型解读 |
| 项目对比 | 多项目数据 | 对比矩阵 + 排名 | SQL聚合 + 大模型对比分析 |
| 风险预测 | 历史隐患+评分数据 | 风险等级 + 预测说明 | 统计模型 + 大模型解读 |
| 自动报告 | 综合业务数据 | 结构化分析报告 | 多Agent协作生成 |

#### 5.4.2 风险预测模型

```yaml
risk_prediction:
  # 基于规则+统计的轻量级预测方案
  approach: "rule_based_statistical"

  risk_factors:
    - name: "隐患趋势"
      weight: 0.3
      calculation: "近3月隐患数量环比增长率"
    - name: "整改及时率"
      weight: 0.25
      calculation: "按时整改数/应整改总数"
    - name: "评分趋势"
      weight: 0.2
      calculation: "近3次巡查评分变化趋势"
    - name: "重大隐患占比"
      weight: 0.15
      calculation: "重大及以上隐患数/总隐患数"
    - name: "巡查频次"
      weight: 0.1
      calculation: "近3月巡查次数"

  risk_levels:
    high: "综合风险值 >= 0.7"
    medium: "0.4 <= 综合风险值 < 0.7"
    low: "综合风险值 < 0.4"

  output:
    - risk_score: "风险评分（0-100）"
    - risk_level: "风险等级（高/中/低）"
    - risk_factors: "各风险因子详情"
    - prediction_text: "大模型生成的风险解读文字"
```

### 5.5 方案生成模块

#### 5.5.1 方案生成流程

```
隐患/问题输入
    │
    ├──→ RAG检索相似历史案例
    │
    ├──→ 知识图谱查询关联规范条文
    │
    ├──→ 检索匹配的整改措施库
    │
    ▼
┌──────────────────┐
│  大模型方案生成    │
│                  │
│  输入：           │
│  - 隐患描述       │
│  - 相似案例       │
│  - 规范条文       │
│  - 整改措施       │
│  - 项目上下文     │
│                  │
│  输出：           │
│  - 方向性建议     │
│  - 操作步骤清单   │
│  - 关联依据       │
└──────────────────┘
```

#### 5.5.2 方案输出模板

```markdown
## 整改方案建议

### 方向性建议
{大模型生成的总体整改方向和策略建议，2-3句话概括}

### 具体操作步骤

#### 第一步：{步骤名称}
- **操作内容**：{具体操作描述}
- **依据规范**：[{规范编号}]({规范链接}) {条文内容摘要}
- **参考案例**：[{案例名称}]({案例链接}) {案例关键信息}
- **预计工期**：{工期估算}
- **所需资源**：{人力/材料/设备}

#### 第二步：{步骤名称}
...

### 整改验收标准
- {验收标准1}
- {验收标准2}
...

### 注意事项
- {注意事项1}
- {注意事项2}
...
```

---

## 6. 交互层设计

### 6.1 PC端悬浮对话窗口

#### 6.1.1 交互设计

```
┌─────────────────────────────────────────────┐
│  系统主界面                                   │
│  ┌─────────────────────────────────────┐    │
│  │                                     │    │
│  │         业务内容区域                  │    │
│  │                                     │    │
│  │                                     │    │
│  │                                     │    │
│  └─────────────────────────────────────┘    │
│                                             │
│                              ┌───────────┐  │
│                              │  AI 助手   │  │  ← 悬浮按钮（右下角）
│                              └─────┬─────┘  │
│                                    │ 点击展开  │
│                              ┌─────┴─────┐  │
│                              │ ┌───────┐ │  │
│                              │ │项目：XX │ │  │  ← 项目上下文指示
│                              │ └───────┘ │  │
│                              │ ┌───────┐ │  │
│                              │ │快速入口 │ │  │
│                              │ │·隐患查询│ │  │
│                              │ │·趋势分析│ │  │
│                              │ │·方案推荐│ │  │
│                              │ │·知识问答│ │  │
│                              │ └───────┘ │  │
│                              │           │  │
│                              │ 对话区域   │  │
│                              │ ...       │  │
│                              │           │  │
│                              │ ┌───────┐ │  │
│                              │ │输入框  │ │  │
│                              │ └───────┘ │  │
│                              └───────────┘  │
└─────────────────────────────────────────────┘
```

#### 6.1.2 悬浮窗口功能规格

| 功能 | 说明 |
|------|------|
| 全局悬浮 | 始终可见，不遮挡主业务操作，可拖拽定位 |
| 项目上下文自动聚焦 | 切换到项目页面时，自动识别当前项目并设置对话上下文 |
| 快速入口 | 提供常用AI功能的快捷按钮 |
| 对话历史 | 保留当前会话的对话历史，支持清空 |
| 流式输出 | AI回答采用打字机效果流式展示 |
| 溯源跳转 | 回答中的数据引用可点击跳转到对应业务页面 |
| 富文本渲染 | 支持Markdown渲染、表格展示、图表嵌入 |
| 窗口状态 | 支持最小化/展开/关闭，记住用户偏好 |

#### 6.1.3 项目上下文自动聚焦机制

```javascript
// 前端上下文监听逻辑
class AIContextManager {
  // 监听路由变化，自动识别项目上下文
  watchRouteChange() {
    router.afterEach((to) => {
      const projectId = this.extractProjectId(to);
      if (projectId) {
        this.updateContext({
          project_id: projectId,
          project_name: this.getProjectName(projectId),
          page_type: this.identifyPageType(to), // 隐患列表/巡查报告/评分明细等
        });
        // 通知AI后端更新上下文
        this.notifyAIContextUpdate();
      }
    });
  }

  // 页面数据联动：用户选中数据时自动带入对话
  watchSelectionChange() {
    eventBus.on('data-selected', (selection) => {
      this.updateContext({
        selected_data: selection, // 选中的隐患/巡查记录等
      });
    });
  }
}
```

### 6.2 APP端AI入口

#### 6.2.1 入口设计

```
┌──────────────────┐
│  APP首页          │
│  ┌──────────────┐│
│  │  底部导航栏    ││
│  │  首页 巡查    ││
│  │  隐患 我的    ││
│  └──────────────┘│
│                  │
│  ┌──────────────┐│
│  │  AI助手入口   ││  ← 首页卡片入口 + 底部导航栏入口
│  │  "有问题问AI" ││
│  └──────────────┘│
│                  │
│  ┌──────────────┐│
│  │  场景化AI入口  ││  ← 嵌入业务流程
│  │  隐患详情页:   ││
│  │  [AI整改建议]  ││
│  │  巡查报告页:   ││
│  │  [AI生成报告]  ││
│  └──────────────┘│
└──────────────────┘
```

#### 6.2.2 APP端功能差异

| 功能 | PC端 | APP端 |
|------|------|-------|
| 悬浮窗口 | 支持 | 不支持（独立页面） |
| 语音输入 | 可选 | 支持（巡查场景常用） |
| 图片识别 | 可选 | 支持（拍照识别隐患） |
| 快速入口 | 悬浮窗内 | 首页卡片 + 业务流程内嵌 |
| 数据溯源 | 页面跳转 | 页面跳转 |
| 报告编辑 | 在线编辑 | 查看 + 简单编辑 |

---

## 7. 数据溯源方案设计

### 7.1 溯源体系架构

```
┌──────────────────────────────────────────────────────────┐
│                    数据溯源体系                             │
│                                                          │
│  ┌────────────────────────────────────────────────────┐  │
│  │              溯源标记生成层                          │  │
│  │                                                    │  │
│  │  SQL查询结果 → 生成溯源标记 [source:query_id:row]   │  │
│  │  RAG检索结果 → 生成溯源标记 [source:doc_id:chunk]   │  │
│  │  图谱查询结果 → 生成溯源标记 [source:entity:relation]│  │
│  │  案例检索结果 → 生成溯源标记 [source:case_id]       │  │
│  └──────────────────────┬─────────────────────────────┘  │
│                         │                                │
│  ┌──────────────────────┴─────────────────────────────┐  │
│  │              溯源信息存储层                          │  │
│  │                                                    │  │
│  │  trace_records:                                    │  │
│  │  ├── trace_id: 溯源唯一标识                         │  │
│  │  ├── session_id: 会话ID                            │  │
│  │  ├── message_id: 消息ID                            │  │
│  │  ├── source_type: 数据源类型                        │  │
│  │  ├── source_id: 数据源ID                            │  │
│  │  ├── source_detail: 数据源详情（JSON）               │  │
│  │  ├── query_sql: 执行的SQL（数据查询类）              │  │
│  │  ├── query_params: 查询参数                         │  │
│  │  ├── result_summary: 结果摘要                       │  │
│  │  └── created_at: 创建时间                           │  │
│  └──────────────────────┬─────────────────────────────┘  │
│                         │                                │
│  ┌──────────────────────┴─────────────────────────────┐  │
│  │              溯源展示与跳转层                        │  │
│  │                                                    │  │
│  │  前端渲染：                                         │  │
│  │  - 数据引用 → 可点击链接 → 跳转到数据详情页          │  │
│  │  - 规范引用 → 可点击链接 → 打开规范条文详情          │  │
│  │  - 案例引用 → 可点击链接 → 打开案例详情              │  │
│  │  - 图表数据 → 悬浮提示 → 显示原始数据表格            │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

### 7.2 溯源标记格式

```yaml
# 溯源标记格式定义
source_marker:
  format: "[source:{type}:{id}]"

  types:
    query_result:
      # 数据查询结果溯源
      marker: "[source:query:{trace_id}]"
      jump_action: "navigate_to_data_detail"
      example: "本月共发现隐患 [source:query:tr_20260421_001] 47 条"

    regulation:
      # 规范条文溯源
      marker: "[source:reg:{regulation_code}:{chapter_id}]"
      jump_action: "open_regulation_detail"
      example: "根据 [source:reg:JGJ59-2011:ch3_2] JGJ59-2011 第3.2条规定..."

    case:
      # 历史案例溯源
      marker: "[source:case:{case_id}]"
      jump_action: "open_case_detail"
      example: "参考 [source:case:HC_20250815_003] XX项目脚手架整改案例..."

    report:
      # 报告数据溯源
      marker: "[source:report:{report_id}]"
      jump_action: "open_report_detail"
      example: "根据 [source:report:RPT_20260415_012] 上次诊治报告..."

    chart:
      # 图表数据溯源
      marker: "[source:chart:{chart_id}]"
      jump_action: "show_data_table"
      example: "隐患趋势如下 [source:chart:CHT_20260421_001]"
```

### 7.3 溯源数据表设计

```sql
-- AI溯源记录表
CREATE TABLE ai_trace_record (
    id              BIGINT PRIMARY KEY AUTO_INCREMENT,
    trace_id        VARCHAR(64) NOT NULL UNIQUE COMMENT '溯源唯一标识',
    tenant_id       VARCHAR(32) NOT NULL COMMENT '租户ID',
    session_id      VARCHAR(64) NOT NULL COMMENT '会话ID',
    message_id      VARCHAR(64) NOT NULL COMMENT '消息ID',
    source_type     VARCHAR(32) NOT NULL COMMENT '数据源类型',
    source_id       VARCHAR(128) NOT NULL COMMENT '数据源ID',
    source_detail   JSON COMMENT '数据源详情',
    query_sql       TEXT COMMENT '执行的SQL语句',
    query_params    JSON COMMENT '查询参数',
    result_summary  TEXT COMMENT '结果摘要',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_session (session_id),
    INDEX idx_tenant (tenant_id),
    INDEX idx_message (message_id)
) COMMENT='AI溯源记录表';
```

---

## 8. 知识库管理方案

### 8.1 知识库整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                      知识库管理平台                           │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                    知识获取层                          │  │
│  │                                                      │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │  │
│  │  │  系统自动获取  │  │  用户手动上传  │  │  外部同步   │ │  │
│  │  │              │  │              │  │            │ │  │
│  │  │ ·业务数据    │  │ ·PDF文档     │  │ ·法规更新   │ │  │
│  │  │ ·报告文档    │  │ ·Word文档    │  │ ·标准变更   │ │  │
│  │  │ ·案例沉淀    │  │ ·Excel表格   │  │            │ │  │
│  │  └──────────────┘  └──────────────┘  └────────────┘ │  │
│  └──────────────────────────┬───────────────────────────┘  │
│                             │                               │
│  ┌──────────────────────────┴───────────────────────────┐  │
│  │                    知识处理层                          │  │
│  │                                                      │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────────┐ │  │
│  │  │ 文档解析    │  │ 文本分块    │  │  实体/关系抽取  │ │  │
│  │  │ ·PDF解析   │  │ ·语义分块   │  │  ·NER实体识别  │ │  │
│  │  │ ·Word解析  │  │ ·固定分块   │  │  ·关系抽取    │ │  │
│  │  │ ·OCR识别   │  │ ·重叠分块   │  │  ·属性提取    │ │  │
│  │  └────────────┘  └────────────┘  └────────────────┘ │  │
│  └──────────────────────────┬───────────────────────────┘  │
│                             │                               │
│  ┌──────────────────────────┴───────────────────────────┐  │
│  │                    知识存储层（双引擎）                  │  │
│  │                                                      │  │
│  │  ┌─────────────────────┐  ┌───────────────────────┐ │  │
│  │  │   RAG 向量引擎       │  │   知识图谱引擎         │ │  │
│  │  │                     │  │                       │ │  │
│  │  │  ·Milvus向量存储     │  │  ·Neo4j图存储         │ │  │
│  │  │  ·语义相似度检索     │  │  ·实体关系网络         │ │  │
│  │  │  ·混合排序(RRF)     │  │  ·多跳推理查询         │ │  │
│  │  │  ·元数据过滤        │  │  ·路径查询            │ │  │
│  │  └─────────────────────┘  └───────────────────────┘ │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 8.2 RAG方案设计

#### 8.2.1 RAG检索流程

```
用户问题
    │
    ▼
┌──────────────┐
│ Query改写     │ ← 大模型改写用户问题，提升检索质量
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ 多路检索      │
│              │
│ ├── 向量检索  │ ← 语义相似度检索（Milvus）
│ ├── 关键词检索│ ← BM25关键词检索（可选ES）
│ └── 元数据过滤│ ← 按租户、文档类型、时间等过滤
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ 混合排序      │ ← RRF (Reciprocal Rank Fusion) 融合排序
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ 上下文窗口    │ ← 截取Top-K结果，控制Token消耗
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ 大模型生成    │ ← 基于检索结果生成回答
└──────────────┘
```

#### 8.2.2 文本分块策略

```yaml
chunking_strategies:
  # 安全规范文档：按条文分块
  regulation:
    strategy: "structure_based"
    chunk_size: 500
    chunk_overlap: 50
    separators: ["第X条", "X.X", "X.X.X"]
    metadata:
      - regulation_code
      - chapter
      - article_number

  # 诊治报告：按章节分块
  report:
    strategy: "section_based"
    chunk_size: 800
    chunk_overlap: 100
    separators: ["## ", "### ", "一、", "二、"]
    metadata:
      - report_id
      - project_id
      - report_date

  # 隐患描述：单条分块
  hazard:
    strategy: "single_record"
    chunk_size: null  # 不分块
    metadata:
      - hazard_id
      - project_id
      - level
      - category

  # 用户上传文档：语义分块
  user_document:
    strategy: "semantic"
    chunk_size: 600
    chunk_overlap: 100
    semantic_threshold: 0.7
```

#### 8.2.3 检索参数配置

```yaml
retrieval_config:
  # 向量检索参数
  vector_search:
    top_k: 10
    score_threshold: 0.65
    rerank: true
    rerank_model: "bge-reranker-v2-m3"

  # 混合检索参数
  hybrid_search:
    vector_weight: 0.7
    keyword_weight: 0.3
    fusion_method: "rrf"  # Reciprocal Rank Fusion
    rrf_k: 60

  # 上下文窗口控制
  context_window:
    max_chunks: 8
    max_tokens: 4000
    enable_compression: true  # 启用上下文压缩节省Token
```

### 8.3 知识图谱方案

#### 8.3.1 知识图谱本体设计

```
┌─────────────────────────────────────────────────────────────┐
│                    知识图谱本体（Schema）                      │
│                                                             │
│  核心实体类型：                                               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │
│  │ 安全规范  │ │ 检查项   │ │ 隐患类型  │ │  整改措施    │  │
│  │Regulation│ │CheckItem │ │HazardType│ │Rectification │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │
│  │  项目    │ │  案例    │ │  部位    │ │  违规行为    │  │
│  │ Project  │ │  Case   │ │  Part   │ │ Violation    │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │
│                                                             │
│  核心关系类型：                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  规范 --[包含条文]--> 条文                              │  │
│  │  条文 --[要求]--> 检查项                               │  │
│  │  检查项 --[对应]--> 隐患类型                           │  │
│  │  隐患类型 --[关联部位]--> 部位                          │  │
│  │  隐患类型 --[对应措施]--> 整改措施                      │  │
│  │  隐患类型 --[违反]--> 条文                              │  │
│  │  整改措施 --[依据]--> 条文                              │  │
│  │  案例 --[涉及隐患]--> 隐患类型                          │  │
│  │  案例 --[采取整改]--> 整改措施                          │  │
│  │  案例 --[所属项目]--> 项目                              │  │
│  │  部位 --[属于]--> 项目                                  │  │
│  │  违规行为 --[违反]--> 条文                              │  │
│  │  违规行为 --[导致]--> 隐患类型                          │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

#### 8.3.2 知识图谱存储设计

```cypher
// Neo4j 节点与关系示例

// 规范条文节点
CREATE (r:Regulation {
  code: "JGJ59-2011",
  name: "建筑施工安全检查标准",
  chapter: "3.2",
  article: "3.2.3",
  content: "施工现场的临时用电应采用TN-S接零保护系统...",
  effective_date: "2012-07-01"
})

// 检查项节点
CREATE (c:CheckItem {
  id: "CI_ELEC_001",
  name: "临时用电系统",
  category: "用电安全",
  max_score: 10,
  weight: 0.05
})

// 隐患类型节点
CREATE (h:HazardType {
  id: "HZ_ELEC_001",
  name: "临时用电未采用TN-S系统",
  level: "较大",
  category: "用电安全"
})

// 整改措施节点
CREATE (m:Rectification {
  id: "RC_ELEC_001",
  name: "改造临时用电系统为TN-S接零保护系统",
  steps: ["1.编制临时用电方案", "2.采购PE线及配件", "3.改造配电系统", "4.测试验收"],
  estimated_duration: "3-5天",
  required_resources: ["电工2名", "PE线缆", "漏电保护器"]
})

// 关系
CREATE (r)-[:REQUIRES]->(c)
CREATE (c)-[:CORRESPONDS_TO]->(h)
CREATE (h)-[:RECTIFIED_BY]->(m)
CREATE (m)-[:BASED_ON]->(r)
```

#### 8.3.3 知识图谱查询场景

```cypher
// 场景1：给定隐患，查询关联的规范条文和整改措施
MATCH (h:HazardType {name: $hazard_name})
OPTIONAL MATCH (h)-[:VIOLATES]->(a:Article)-[:BELONGS_TO]->(r:Regulation)
OPTIONAL MATCH (h)-[:RECTIFIED_BY]->(m:Rectification)
OPTIONAL MATCH (h)-[:RELATED_PART]->(p:Part)
RETURN h, collect(DISTINCT a) as articles, collect(DISTINCT r) as regulations,
       collect(DISTINCT m) as measures, collect(DISTINCT p) as parts

// 场景2：给定检查项，查询相关的历史案例
MATCH (c:CheckItem {name: $check_item_name})
MATCH (c)-[:CORRESPONDS_TO]->(h:HazardType)
MATCH (case:Case)-[:INVOLVES_HAZARD]->(h)
WHERE case.tenant_id = $tenant_id
RETURN case LIMIT 5

// 场景3：多跳推理 - 从违规行为到完整整改链路
MATCH (v:Violation {name: $violation_name})
MATCH (v)-[:LEADS_TO]->(h:HazardType)
MATCH (h)-[:RECTIFIED_BY]->(m:Rectification)
MATCH (m)-[:BASED_ON]->(a:Article)-[:BELONGS_TO]->(r:Regulation)
MATCH (case:Case)-[:INVOLVES_HAZARD]->(h)
RETURN v, h, m, a, r, collect(DISTINCT case) as cases
```

### 8.4 知识库管理功能

#### 8.4.1 系统自动获取

```yaml
auto_acquisition:
  # 业务数据自动入库
  business_data:
    - source: "隐患数据"
      trigger: "隐患创建/更新时"
      action: "向量化 + 实体抽取 → 入向量库 + 图谱"
    - source: "诊治报告"
      trigger: "报告提交后"
      action: "文档解析 → 分块向量化 → 入向量库"
    - source: "评分数据"
      trigger: "评分确认后"
      action: "统计数据更新 → 图谱属性更新"

  # 案例自动沉淀
  case_mining:
    trigger: "隐患整改完成后"
    process:
      - "提取隐患描述、整改过程、整改结果"
      - "生成案例摘要"
      - "抽取关键实体和关系"
      - "入库向量库 + 知识图谱"
```

#### 8.4.2 用户上传管理

```yaml
user_upload:
  supported_formats:
    - pdf: "PDF文档（支持OCR）"
    - docx: "Word文档"
    - xlsx: "Excel表格"
    - txt: "纯文本"
    - md: "Markdown文档"

  processing_pipeline:
    1_parse: "文档解析（提取文本内容）"
    2_chunk: "智能分块（根据文档类型选择策略）"
    3_embed: "向量化（调用Embedding API）"
    4_store: "存储（向量库 + 元数据）"
    5_extract: "实体抽取（可选，构建知识图谱）"
    6_index: "建立索引"

  management_features:
    - document_list: "文档列表（名称、类型、大小、上传时间、状态）"
    - chunk_preview: "分块预览（查看分块效果）"
    - delete_document: "删除文档（级联删除向量数据）"
    - reprocess: "重新处理（修改分块策略后重新入库）"
    - scope_control: "可见范围控制（租户级/项目级/个人级）"
```

---

## 9. 诊治报告自动生成方案

### 9.1 报告生成流程

```
用户触发"生成诊治报告"
    │
    ▼
┌──────────────────┐
│  数据收集         │
│                  │
│  ·项目基本信息    │
│  ·本次巡查评分    │
│  ·评分明细数据    │
│  ·隐患清单        │
│  ·历史巡查对比    │
│  ·相关规范条文    │
│  ·相似案例参考    │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  报告结构规划     │ ← 按报告模板确定各章节内容
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  分章节生成       │ ← 并行生成各章节内容
│                  │
│  ├── 项目概况     │
│  ├── 检查情况     │
│  ├── 评分分析     │
│  ├── 隐患清单     │
│  ├── 风险评估     │
│  ├── 整改建议     │
│  └── 总结与展望   │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  报告整合         │ ← 合并各章节，统一格式
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  质量检查         │ ← 数据准确性校验 + 格式校验
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  输出初稿         │ ← 进入人工审核修改流程
└──────────────────┘
```

### 9.2 报告模板设计

```yaml
report_template:
  title: "{project_name} 安全管理诊治报告"
  metadata:
    - report_no: "报告编号"
    - project_name: "项目名称"
    - inspection_date: "诊治日期"
    - inspector: "诊治人员"
    - report_status: "报告状态"

  sections:
    - id: "overview"
      title: "一、项目概况"
      content_source: "项目数据"
      generation_mode: "template_fill"  # 模板填充

    - id: "inspection_summary"
      title: "二、检查情况概述"
      content_source: "巡查数据 + 评分数据"
      generation_mode: "data_summary"  # 数据摘要

    - id: "score_analysis"
      title: "三、评分分析"
      sub_sections:
        - "3.1 综合评分"
        - "3.2 各项评分明细"
        - "3.3 与历史评分对比"
        - "3.4 扣分项分析"
      content_source: "评分数据 + 历史评分"
      generation_mode: "analysis"  # AI分析生成

    - id: "hazard_list"
      title: "四、隐患清单"
      sub_sections:
        - "4.1 重大隐患"
        - "4.2 较大隐患"
        - "4.3 一般隐患"
      content_source: "隐患数据"
      generation_mode: "structured_list"  # 结构化列表

    - id: "risk_assessment"
      title: "五、风险评估"
      content_source: "隐患数据 + 评分数据 + 历史数据"
      generation_mode: "ai_analysis"  # AI深度分析

    - id: "recommendations"
      title: "六、整改建议"
      sub_sections:
        - "6.1 总体建议方向"
        - "6.2 重点隐患整改方案"
        - "6.3 系统性改进建议"
      content_source: "隐患数据 + 规范条文 + 历史案例"
      generation_mode: "ai_recommendation"  # AI方案推荐

    - id: "conclusion"
      title: "七、总结"
      content_source: "综合以上内容"
      generation_mode: "ai_summary"  # AI总结
```

### 9.3 报告生成Prompt设计

```yaml
report_generation_prompt:
  system: |
    你是一位专业的建筑施工安全管理诊治专家。请根据提供的项目数据、巡查数据、
    隐患数据和评分数据，生成一份专业的诊治报告。

    报告要求：
    1. 语言专业、客观、准确
    2. 数据引用需标注溯源标记
    3. 整改建议需引用具体规范条文
    4. 评分分析需包含趋势对比
    5. 风险评估需给出明确的风险等级

  section_prompt:
    score_analysis: |
      请根据以下评分数据生成评分分析章节：

      ## 评分数据
      {score_data}

      ## 历史评分
      {history_scores}

      ## 评分规则
      {scoring_rules}

      要求：
      1. 分析各检查项得分情况
      2. 与历史评分对比，指出变化趋势
      3. 重点分析扣分项
      4. 给出评分改善建议

    recommendations: |
      请根据以下信息生成整改建议章节：

      ## 隐患清单
      {hazard_list}

      ## 相关规范条文
      {regulations}

      ## 相似案例
      {similar_cases}

      要求：
      1. 先给出总体建议方向（2-3句话）
      2. 针对重大隐患给出具体整改方案
      3. 每个方案需包含：操作步骤、依据规范、参考案例
      4. 给出系统性改进建议
```

### 9.4 报告审核流程

```
AI生成初稿
    │
    ▼
┌──────────────┐
│ 诊治人员审核   │
│              │
│ ·查看报告内容  │
│ ·修改AI生成内容│
│ ·补充个人意见  │
│ ·调整格式排版  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ 提交报告      │
│              │
│ ·标记审核通过  │
│ ·记录修改痕迹  │
│ ·生成最终版本  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ 报告归档      │
│              │
│ ·存入业务系统  │
│ ·入库知识库    │
│ ·案例沉淀      │
└──────────────┘
```

---

## 10. API设计

### 10.1 API总览

| 模块 | 接口 | 方法 | 说明 |
|------|------|------|------|
| 对话 | /api/v1/ai/chat | POST | 发送对话消息 |
| 对话 | /api/v1/ai/chat/stream | POST | 流式对话（SSE） |
| 对话 | /api/v1/ai/chat/history | GET | 获取对话历史 |
| 对话 | /api/v1/ai/chat/context | PUT | 更新对话上下文 |
| 报告 | /api/v1/ai/report/generate | POST | 生成诊治报告 |
| 报告 | /api/v1/ai/report/{id} | GET | 获取报告详情 |
| 报告 | /api/v1/ai/report/{id}/submit | POST | 提交审核后报告 |
| 知识库 | /api/v1/ai/knowledge/upload | POST | 上传知识文档 |
| 知识库 | /api/v1/ai/knowledge/documents | GET | 获取文档列表 |
| 知识库 | /api/v1/ai/knowledge/documents/{id} | DELETE | 删除文档 |
| 知识库 | /api/v1/ai/knowledge/search | POST | 知识检索 |
| 溯源 | /api/v1/ai/trace/{trace_id} | GET | 获取溯源详情 |
| 分析 | /api/v1/ai/analysis/trend | POST | 趋势分析 |
| 分析 | /api/v1/ai/analysis/compare | POST | 项目对比 |
| 分析 | /api/v1/ai/analysis/risk | POST | 风险预测 |

### 10.2 核心接口详细定义

#### 10.2.1 对话接口

```json
// POST /api/v1/ai/chat
// 发送对话消息
{
  "request": {
    "session_id": "string, 会话ID（首次为空，后续传入）",
    "message": "string, 用户消息内容",
    "context": {
      "project_id": "string, 当前项目ID（可选，悬浮窗自动传入）",
      "page_type": "string, 当前页面类型（可选）",
      "selected_data": "object, 当前选中的数据（可选）"
    },
    "attachments": [
      {
        "type": "image|document",
        "url": "string, 附件URL"
      }
    ]
  },
  "response": {
    "session_id": "string",
    "message_id": "string",
    "intent": "string, 识别的意图",
    "content": "string, AI回答内容（Markdown格式）",
    "trace_markers": [
      {
        "marker": "string, 溯源标记文本",
        "trace_id": "string, 溯源ID",
        "type": "string, 溯源类型",
        "jump_url": "string, 跳转URL"
      }
    ],
    "suggested_actions": [
      {
        "label": "string, 建议操作文本",
        "action": "string, 操作类型",
        "params": "object, 操作参数"
      }
    ],
    "metadata": {
      "model": "string, 使用的模型",
      "tokens_used": "integer, Token消耗",
      "latency_ms": "integer, 响应延迟"
    }
  }
}
```

#### 10.2.2 流式对话接口

```json
// POST /api/v1/ai/chat/stream
// 流式对话（SSE），请求参数同上
// 响应格式：Server-Sent Events

// SSE事件类型：
// event: message_start  - 消息开始
// event: content_delta  - 内容增量（打字机效果）
// event: trace_marker   - 溯源标记
// event: message_end    - 消息结束
// event: error          - 错误信息

// 示例：
// event: content_delta
// data: {"content": "本月"}
//
// event: content_delta
// data: {"content": "共发现隐患"}
//
// event: trace_marker
// data: {"marker": "[source:query:tr_001]", "trace_id": "tr_001", "type": "query_result", "jump_url": "/hazards?project=xx"}
//
// event: content_delta
// data: {"content": " 47 条"}
//
// event: message_end
// data: {"message_id": "msg_001", "tokens_used": 1523}
```

#### 10.2.3 报告生成接口

```json
// POST /api/v1/ai/report/generate
// 生成诊治报告
{
  "request": {
    "project_id": "string, 项目ID（必填）",
    "inspection_id": "string, 巡查/诊治记录ID（必填）",
    "template_id": "string, 报告模板ID（可选，默认标准模板）",
    "options": {
      "include_history": "boolean, 是否包含历史对比（默认true）",
      "include_cases": "boolean, 是否包含相似案例（默认true）",
      "language_style": "string, 语言风格：professional|concise|detailed"
    }
  },
  "response": {
    "task_id": "string, 异步任务ID",
    "status": "processing",
    "estimated_time": "integer, 预计生成时间（秒）"
  }
}

// GET /api/v1/ai/report/{id}
// 获取报告详情
{
  "response": {
    "id": "string, 报告ID",
    "status": "draft|reviewed|submitted",
    "project_id": "string",
    "inspection_id": "string",
    "content": {
      "title": "string",
      "sections": [
        {
          "id": "string",
          "title": "string",
          "content": "string, Markdown格式",
          "ai_generated": "boolean, 是否AI生成",
          "edited": "boolean, 是否已被人工修改",
          "trace_markers": []
        }
      ]
    },
    "metadata": {
      "generated_at": "datetime",
      "generated_by": "ai",
      "model": "string",
      "tokens_used": "integer",
      "reviewed_by": "string, 审核人",
      "reviewed_at": "datetime"
    }
  }
}

// POST /api/v1/ai/report/{id}/submit
// 提交审核后报告
{
  "request": {
    "content": {
      "sections": [
        {
          "id": "string",
          "content": "string, 修改后的内容"
        }
      ]
    },
    "review_comment": "string, 审核意见（可选）"
  },
  "response": {
    "id": "string",
    "status": "submitted",
    "submitted_at": "datetime"
  }
}
```

#### 10.2.4 知识库管理接口

```json
// POST /api/v1/ai/knowledge/upload
// 上传知识文档
// Content-Type: multipart/form-data
{
  "request": {
    "file": "File, 文档文件",
    "title": "string, 文档标题",
    "category": "string, 文档分类（regulation|case|guide|other）",
    "scope": "string, 可见范围（tenant|project|personal）",
    "project_id": "string, 项目ID（scope=project时必填）",
    "chunking_strategy": "string, 分块策略（auto|regulation|semantic）"
  },
  "response": {
    "document_id": "string",
    "status": "processing",
    "file_name": "string",
    "chunk_count": "integer, 预计分块数量"
  }
}

// POST /api/v1/ai/knowledge/search
// 知识检索
{
  "request": {
    "query": "string, 检索问题",
    "filters": {
      "category": "string, 文档分类过滤",
      "date_range": {
        "start": "date",
        "end": "date"
      }
    },
    "top_k": "integer, 返回数量（默认5）",
    "search_type": "string, 检索类型：vector|keyword|hybrid"
  },
  "response": {
    "results": [
      {
        "chunk_id": "string",
        "content": "string, 文本内容",
        "source": {
          "document_id": "string",
          "document_title": "string",
          "category": "string"
        },
        "score": "float, 相关度分数",
        "highlights": ["string, 高亮片段"]
      }
    ],
    "total": "integer"
  }
}
```

#### 10.2.5 分析接口

```json
// POST /api/v1/ai/analysis/trend
// 趋势分析
{
  "request": {
    "project_ids": ["string, 项目ID列表（为空则分析全部项目）"],
    "metrics": ["string, 分析指标：hazard_count|score|rectification_rate"],
    "time_range": {
      "start": "date",
      "end": "date",
      "granularity": "string, 粒度：day|week|month"
    }
  },
  "response": {
    "analysis_id": "string",
    "summary": "string, AI生成的趋势分析文字",
    "chart_data": {
      "type": "line|bar",
      "series": [
        {
          "name": "string",
          "data": [{"x": "string", "y": "number"}]
        }
      ]
    },
    "insights": [
      {
        "type": "string, insight类型",
        "description": "string, 洞察描述",
        "trace_id": "string"
      }
    ]
  }
}

// POST /api/v1/ai/analysis/risk
// 风险预测
{
  "request": {
    "project_ids": ["string, 项目ID列表（为空则分析全部项目）"],
    "prediction_scope": "string, 预测范围：next_month|next_quarter"
  },
  "response": {
    "analysis_id": "string",
    "predictions": [
      {
        "project_id": "string",
        "project_name": "string",
        "risk_score": "number, 0-100",
        "risk_level": "string, high|medium|low",
        "risk_factors": [
          {
            "name": "string, 风险因子名称",
            "value": "number, 因子值",
            "weight": "number, 权重",
            "description": "string, 说明"
          }
        ],
        "suggestion": "string, AI建议"
      }
    ]
  }
}
```

#### 10.2.6 溯源接口

```json
// GET /api/v1/ai/trace/{trace_id}
// 获取溯源详情
{
  "response": {
    "trace_id": "string",
    "source_type": "string, query_result|regulation|case|report|chart",
    "source_detail": {
      "query_sql": "string, 原始SQL（数据查询类）",
      "query_params": "object, 查询参数",
      "result_data": "object/array, 原始查询结果",
      "result_count": "integer, 结果数量"
    },
    "regulation_detail": {
      "code": "string, 规范编号",
      "chapter": "string, 章节",
      "content": "string, 条文内容"
    },
    "case_detail": {
      "case_id": "string",
      "title": "string, 案例标题",
      "project_name": "string",
      "summary": "string, 案例摘要"
    },
    "created_at": "datetime"
  }
}
```

---

## 11. 性能与成本优化

### 11.1 Token节省策略

Token消耗是AI系统运营成本的核心。本方案从以下多个维度进行优化：

```
┌─────────────────────────────────────────────────────────────┐
│                    Token节省策略体系                          │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  1. 知识图谱优先查询                                    │  │
│  │     结构化问题优先走图谱查询，避免RAG检索大量文本         │  │
│  │     预估节省：30-50%（知识问答场景）                     │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  2. RAG精准检索 + 上下文压缩                           │  │
│  │     ·混合检索提高召回精度，减少无关内容                  │  │
│  │     ·LLMLingua/上下文压缩，压缩率30-50%                │  │
│  │     ·控制Top-K数量，限制上下文窗口大小                   │  │
│  │     预估节省：40-60%（RAG场景）                         │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  3. 缓存策略                                          │  │
│  │     ·语义缓存：相似问题命中缓存直接返回                  │  │
│  │     ·数据缓存：频繁查询的数据结果缓存                    │  │
│  │     ·会话缓存：同一会话的上下文复用                      │  │
│  │     预估节省：20-30%（重复/相似问题场景）                │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  4. 分级模型路由                                       │  │
│  │     ·简单查询：小参数模型（成本降低60-80%）              │  │
│  │     ·复杂分析：大参数模型                               │  │
│  │     ·意图识别：专用小模型                               │  │
│  │     预估节省：30-40%（整体）                             │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  5. Prompt优化                                        │  │
│  │     ·精简System Prompt，去除冗余指令                    │  │
│  │     ·使用Few-shot替代长描述                            │  │
│  │     ·动态上下文注入，按需加载                           │  │
│  │     预估节省：15-25%                                   │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  6. 数据预聚合                                        │  │
│  │     ·常用统计数据预计算（日报/周报/月报）                │  │
│  │     ·AI查询时直接读取聚合结果，避免全表扫描              │  │
│  │     ·减少SQL执行时间和返回数据量                        │  │
│  │     预估节省：20-30%（数据查询场景）                     │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 11.2 语义缓存设计

```yaml
semantic_cache:
  # 基于向量相似度的语义缓存
  # 相似问题直接返回缓存结果，避免重复调用大模型

  implementation:
    # 使用Redis + 向量相似度
    store: "Redis"
    embedding_model: "BGE-M3"

  matching:
    similarity_threshold: 0.92  # 相似度阈值
    time_to_live: 3600          # 缓存有效期（秒）
    max_cache_size: 10000       # 最大缓存条目

  cache_key_generation:
    # 缓存Key生成策略
    inputs:
      - user_query_embedding    # 用户问题向量
      - intent_type             # 意图类型
      - project_context_hash    # 项目上下文哈希
      - tenant_id               # 租户ID

  invalidation:
    # 缓存失效策略
    triggers:
      - data_updated: "业务数据变更时失效相关缓存"
      - knowledge_updated: "知识库更新时失效相关缓存"
      - time_expired: "缓存过期自动失效"
```

### 11.3 性能指标目标

| 指标 | 目标值 | 说明 |
|------|--------|------|
| 首Token延迟 | < 1.5s | 用户发送消息到第一个Token返回 |
| 完整回答延迟 | < 8s | 简单查询类问题 |
| 完整回答延迟 | < 15s | 复杂分析类问题 |
| 报告生成时间 | < 30s | 诊治报告初稿生成 |
| 意图识别延迟 | < 500ms | 意图分类响应时间 |
| 缓存命中率 | > 25% | 语义缓存命中率 |
| 并发支持 | > 100 QPS | 单租户并发 |

### 11.4 异步处理机制

```yaml
async_processing:
  # 需要异步处理的场景
  scenarios:
    report_generation:
      mode: "message_queue"
      queue: "ai.report.generation"
      timeout: 120  # 超时时间（秒）
      callback: "websocket|polling"
      progress_notification: true

    knowledge_indexing:
      mode: "message_queue"
      queue: "ai.knowledge.indexing"
      timeout: 300
      callback: "polling"
      progress_notification: true

    batch_analysis:
      mode: "message_queue"
      queue: "ai.analysis.batch"
      timeout: 600
      callback: "polling"
      progress_notification: true

  # 同步处理的场景
  sync_scenarios:
    - chat_message: "对话消息（流式输出）"
    - intent_recognition: "意图识别"
    - data_query: "数据查询"
    - knowledge_search: "知识检索"
```

---

## 12. 安全与隐私设计

### 12.1 多租户数据隔离

```
┌─────────────────────────────────────────────────────────────┐
│                    多租户隔离架构                             │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  应用层隔离                                           │  │
│  │  ·请求级租户识别（JWT Token中的tenant_id）             │  │
│  │  ·所有数据库查询自动注入tenant_id过滤条件               │  │
│  │  ·AI对话上下文按租户隔离                               │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  数据层隔离                                           │  │
│  │  ·MySQL：tenant_id字段 + 行级安全策略                  │  │
│  │  ·Milvus：Partition Key按tenant_id分区                │  │
│  │  ·Neo4j：节点属性tenant_id + 查询过滤                  │  │
│  │  ·Redis：Key前缀 tenant:{id}:*                        │  │
│  │  ·MinIO：Bucket按租户隔离或路径前缀隔离                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  AI层隔离                                             │  │
│  │  ·大模型API调用：每个请求携带tenant_id，日志隔离        │  │
│  │  ·RAG检索：向量检索自动过滤tenant_id                   │  │
│  │  ·知识图谱：图谱查询自动过滤tenant_id                  │  │
│  │  ·Prompt上下文：严格限定在当前租户数据范围内            │  │
│  │  ·语义缓存：缓存Key包含tenant_id                      │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 12.2 数据安全措施

```yaml
data_security:
  # 传输安全
  transmission:
    - "全链路HTTPS加密"
    - "SSE连接使用WSS加密"
    - "API签名验证（HMAC-SHA256）"

  # 存储安全
  storage:
    - "敏感数据加密存储（AES-256）"
    - "数据库连接加密（SSL/TLS）"
    - "备份加密"

  # 数据脱敏
  masking:
    rules:
      - field: "person_name"
        strategy: "partial_mask"  # 张** 
      - field: "phone"
        strategy: "partial_mask"  # 138****1234
      - field: "id_card"
        strategy: "full_mask"     # **************
    scope: "AI对话上下文、日志记录、大模型Prompt"

  # SQL注入防护
  sql_protection:
    - "SQL参数化查询"
    - "AI生成的SQL白名单校验（仅允许SELECT）"
    - "SQL关键字黑名单过滤（DROP/DELETE/UPDATE等）"
    - "查询结果集大小限制（最多返回1000行）"
    - "查询超时设置（最长30秒）"
```

### 12.3 权限控制

```yaml
access_control:
  # AI功能权限矩阵
  permission_matrix:
    admin:  # 系统管理员
      - chat: true
      - report_generate: true
      - report_submit: true
      - knowledge_upload: true
      - knowledge_manage: true
      - analysis: true
      - risk_prediction: true

    safety_officer:  # 安全管理人员
      - chat: true
      - report_generate: true
      - report_submit: true
      - knowledge_upload: true
      - knowledge_manage: false
      - analysis: true
      - risk_prediction: true

    inspector:  # 巡查人员
      - chat: true
      - report_generate: true
      - report_submit: false  # 仅生成，不可提交
      - knowledge_upload: false
      - knowledge_manage: false
      - analysis: true
      - risk_prediction: false

    viewer:  # 只读用户
      - chat: true
      - report_generate: false
      - report_submit: false
      - knowledge_upload: false
      - knowledge_manage: false
      - analysis: true
      - risk_prediction: false

  # 项目级数据权限
  data_scope:
    - "用户只能查询其有权限的项目数据"
    - "AI查询自动注入数据权限过滤"
    - "跨项目分析需要项目管理权限"
```

### 12.4 审计日志

```yaml
audit_log:
  # AI操作审计日志
  logged_events:
    - chat_message: "对话消息（用户输入+AI输出摘要）"
    - report_generation: "报告生成（触发人、项目、参数）"
    - report_submission: "报告提交（提交人、修改内容）"
    - knowledge_upload: "知识上传（上传人、文件名、处理状态）"
    - knowledge_delete: "知识删除（操作人、文件名）"
    - data_query: "数据查询（SQL摘要、返回行数）"
    - analysis_execution: "分析执行（分析类型、参数）"

  log_format:
    timestamp: "操作时间"
    tenant_id: "租户ID"
    user_id: "用户ID"
    user_role: "用户角色"
    action: "操作类型"
    resource: "操作资源"
    detail: "操作详情（JSON）"
    ip_address: "IP地址"
    result: "操作结果（success/failure）"

  retention: "180天"
```

---

## 13. 部署架构

### 13.1 部署拓扑

```
┌─────────────────────────────────────────────────────────────┐
│                        用户层                                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ PC浏览器  │  │ 移动APP  │  │ 管理后台  │                  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘                  │
└───────┼──────────────┼──────────────┼───────────────────────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
              ┌────────┴────────┐
              │   CDN / WAF     │
              └────────┬────────┘
                       │
              ┌────────┴────────┐
              │   API Gateway   │
              │  (Kong/Nginx)   │
              └────────┬────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌───────┴──────┐ ┌────┴─────┐ ┌──────┴──────┐
│  业务服务集群  │ │ AI服务集群│ │  数据服务集群 │
│              │ │          │ │             │
│ ·用户服务    │ │ ·Agent   │ │ ·MySQL主从  │
│ ·项目服务    │ │  编排引擎 │ │ ·Milvus集群 │
│ ·巡查服务    │ │ ·RAG     │ │ ·Neo4j     │
│ ·隐患服务    │ │  检索服务 │ │ ·Redis集群 │
│ ·报告服务    │ │ ·报告生成 │ │ ·MinIO     │
│              │ │  服务     │ │ ·Kafka     │
└──────────────┘ └──────────┘ └─────────────┘
                       │
              ┌────────┴────────┐
              │  云端大模型API    │
              │  (DeepSeek/      │
              │   Qwen/GLM)      │
              └─────────────────┘
```

### 13.2 AI服务集群设计

```yaml
ai_service_cluster:
  services:
    # Agent编排服务（无状态，可水平扩展）
    agent_orchestrator:
      replicas: 3
      resources:
        cpu: "4 cores"
        memory: "8GB"
      scaling:
        min_replicas: 2
        max_replicas: 10
        metric: "concurrent_sessions"

    # RAG检索服务（IO密集型）
    rag_service:
      replicas: 2
      resources:
        cpu: "4 cores"
        memory: "16GB"
      scaling:
        min_replicas: 2
        max_replicas: 5
        metric: "request_latency"

    # 报告生成服务（CPU密集型）
    report_service:
      replicas: 2
      resources:
        cpu: "8 cores"
        memory: "16GB"
      scaling:
        min_replicas: 1
        max_replicas: 5
        metric: "queue_length"

    # 知识处理服务（后台任务）
    knowledge_processor:
      replicas: 1
      resources:
        cpu: "4 cores"
        memory: "16GB"
      scaling:
        min_replicas: 1
        max_replicas: 3
        metric: "queue_length"
```

---

## 14. 附录

### 14.1 术语表

| 术语 | 说明 |
|------|------|
| RAG | Retrieval-Augmented Generation，检索增强生成 |
| Agent | AI智能体，具备工具调用能力的AI程序 |
| Embedding | 文本向量化表示 |
| Token | 大模型处理文本的最小单位 |
| SSE | Server-Sent Events，服务器推送事件 |
| CDC | Change Data Capture，变更数据捕获 |
| RRF | Reciprocal Rank Fusion，倒数排名融合 |
| JGJ59 | 《建筑施工安全检查标准》 |
| TN-S | 接零保护系统 |

### 14.2 参考规范与标准

| 编号 | 名称 | 说明 |
|------|------|------|
| JGJ59-2011 | 建筑施工安全检查标准 | 安全检查核心标准 |
| JGJ46-2005 | 施工现场临时用电安全技术规范 | 临时用电规范 |
| JGJ80-2016 | 建筑施工高处作业安全技术规范 | 高处作业规范 |
| JGJ130-2011 | 建筑施工扣件式钢管脚手架安全技术规范 | 脚手架规范 |
| GB/T 50326-2017 | 建设工程项目管理规范 | 项目管理规范 |

### 14.3 版本规划

| 阶段 | 版本 | 核心功能 | 预计周期 |
|------|------|---------|---------|
| Phase 1 | v1.0 | AI数据助理 + AI知识助理 + PC悬浮窗口 + 基础RAG | 3个月 |
| Phase 2 | v1.5 | AI分析助理 + 数据溯源 + 知识图谱基础版 | 2个月 |
| Phase 3 | v2.0 | AI方案助理 + 诊治报告自动生成 + APP端入口 | 3个月 |
| Phase 4 | v2.5 | 语义缓存优化 + 模型路由 + 性能调优 | 1个月 |
| Phase 5 | v3.0 | 风险预测模型 + 多模态能力（图片识别） | 2个月 |

---

> 文档结束
