# MemSaaS 接入指南

> **版本**: 1.3.0  
> **更新日期**: 2026-01-25

---

## 目录

1. [概述](#1-概述)
2. [客户职责概览](#2-客户职责概览)
3. [接入流程](#3-接入流程)
4. [步骤一：客户注册](#4-步骤一客户注册)
5. [步骤二：准备数据库资源](#5-步骤二准备数据库资源)
6. [步骤三：配置数据库](#6-步骤三配置数据库)
7. [日常业务对接](#7-日常业务对接)
8. [配置详解](#8-配置详解)
9. [常见问题](#9-常见问题)

---

## 1. 概述

**MemSaaS** 是专为 AI Agent 打造的通用记忆层中间件（Memory-as-a-Service）。它让您的 AI 应用能够记住用户偏好、对话历史和行为模式。

### 核心能力

| 能力 | 描述 |
|------|------|
| **长期记忆** | 历史记忆语义搜索 |
| **短期记忆** | 毫秒级热点数据访问 |
| **用户画像** | 用户偏好结构化存储 |
| **自动提取** | 基于 AI 的信息自动提取 |

### 架构说明

```
┌─────────────────────────────────────────────────────────────────┐
│                        您的 AI 应用                              │
└─────────────────────────────┬───────────────────────────────────┘
                              │ 调用智能体
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  智能体                                          │
│                                                                 │
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│   │ 读取记忆     │  │ 生成回复     │  │ 保存记忆     │         │
│   └──────┬───────┘  └──────────────┘  └──────┬───────┘         │
│          │                                    │                 │
└──────────┼────────────────────────────────────┼─────────────────┘
           │                                    │
           ▼                                    ▼
┌──────────────────────────────────────────────────────────────────┐
│                    您的云数据库资源                               │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐        │
│  │   Firestore   │  │     Redis     │  │    Zilliz     │        │
│  │   用户画像    │  │     缓存      │  │   向量搜索    │        │
│  └───────────────┘  └───────────────┘  └───────────────┘        │
│          ▲                  ▲                                    │
│          │                  │                                    │
│          └──────────────────┴─── 您可直接操作更新数据            │
└──────────────────────────────────────────────────────────────────┘
```

**核心流程说明**：
1. 您的 AI 应用调用 **智能体**（由您或 MemSys团队搭建）
2. 智能体自动从 **Firestore/Redis/Zilliz** 读取用户记忆
3. 智能体生成个性化回复后，自动保存对话记忆
4. 您可以直接操作 **Firestore** 更新用户业务数据（需同步清除 Redis 缓存）

---

## 2. 客户职责概览

> 💡 本节帮助您快速了解接入前需要准备什么、运行时需要做什么。

### 2.1 MemSaaS 为您承担的工作

接入后，以下核心能力由 MemSaaS **自动处理**，您无需关心：

- ✅ **AI 记忆提取** — 从对话中自动提取用户偏好、事件、情绪等
- ✅ **记忆存储与检索** — 智能索引、语义搜索、缓存加速
- ✅ **用户画像构建** — 自动维护用户特征、偏好、历史摘要

### 2.2 您需要负责的内容

为了让您**完全掌控用户数据**，以下内容由您管理：

| 您的职责 | 为什么这样设计 | 对您的好处 |
|----------|----------------|------------|
| **提供数据库资源** | 数据存储在您自己的云账号中 | 🔒 数据完全私有，您拥有 100% 控制权 |
| **维护用户基础信息** | 昵称、年龄等由您的业务系统管理 | 🔄 与您现有用户体系无缝衔接 |
| **维护业务数据** | IoT、健康等业务数据由您的系统产生 | 📊 灵活对接任何数据源 |
| **定义数据结构** | 不同行业有不同的数据模型 | 🎯 完全适配您的业务场景 |

> 💡 **简单总结**：MemSaaS 负责"让 AI 拥有记忆"，您负责"告诉 AI 用户是谁"。

### 2.3 接入阶段（一次性准备）

```mermaid
flowchart LR
    A[联系 MemSys<br/>获取 API Key] --> B[创建 Firestore]
    B --> C[创建 Redis]
    C --> D[创建 Zilliz]
    D --> E[调用 setup-db<br/>完成配置]
    E --> F[定义 domain_schema]
```

| 步骤 | 客户动作 | 产出 |
|------|----------|------|
| 1 | 联系 MemSys 团队 | 获得 API Key |
| 2 | 在 Firebase 创建数据库 | Firestore 凭证 JSON |
| 3 | 在 Redis Cloud 创建实例 | Redis URL |
| 4 | 在 Zilliz Cloud 创建集合 | Endpoint + Token |
| 5 | 调用 `/admin/setup-db` | 租户激活 |
| 6 | 定义业务数据结构 | domain_schema |

### 2.4 运行阶段（持续维护）

```mermaid
flowchart TD
    subgraph 用户首次使用
        A1[调用 /user/warmup] --> A2[系统自动生成<br/>domain_data 结构]
    end
    
    subgraph 用户资料变更
        B1[用户修改资料] --> B2[更新 Firestore]
        B2 --> B3[清除 Redis 缓存]
    end
    
    subgraph 业务数据更新
        C1[IoT/业务系统<br/>产生新数据] --> C2[更新 Firestore<br/>domain_data]
        C2 --> C3[清除 Redis 缓存]
    end
```

| 场景 | 客户动作 | 详细说明 |
|------|----------|----------|
| **新用户注册** | 调用 `/user/warmup` | [详见第 7.1 节](#71-用户建档) |
| **用户修改资料** | 更新 Firestore + 清缓存 | [详见数据管理指南](customer_data_guide.md) |
| **业务数据更新** | 更新 Firestore + 清缓存 | [详见数据管理指南](customer_data_guide.md) |
| **用户注销** | 调用 `/user/reset` | [详见第 7.3 节](#73-用户注销) |

---

## 3. 接入流程

按顺序完成以下三个步骤：

```
┌──────────────┐     ┌──────────────────┐     ┌──────────────┐
│  步骤一      │     │  步骤二          │     │  步骤三      │
│  客户注册    │ ──► │  准备数据库资源  │ ──► │  配置数据库  │
│  获取API Key │     │  Firestore/Redis │     │  激活租户    │
└──────────────┘     └──────────────────┘     └──────────────┘
```

### 接入检查清单

- [ ] 完成客户注册，获取 API Key
- [ ] 创建 Firestore 数据库
- [ ] 创建 Redis 实例
- [ ] 创建 Zilliz 集合
- [ ] 调用 setup-db 完成数据库配置
- [ ] 上传业务数据结构 (domain_schema)

---

## 3. 步骤一：客户注册

联系 MemSys 团队，我们将为您创建账户并提供：

```
API Key: 77bb24140b0cbaa71359c791aadeed...
```

> 📧 **联系方式**: 请联系您的对接人员获取 API Key

---

## 4. 步骤二：准备数据库资源

### 4.1 创建 Firestore

1. 访问 [Firebase Console](https://console.firebase.google.com)
2. 创建项目 → 启用 Firestore → 数据库位置选择 `us-central1`
3. **项目设置 → 服务账户 → Firebase Admin SDK → 生成新的私钥**
4. 保存 JSON 文件（后续配置时使用）

### 4.2 创建 Redis

1. 访问 [Redis Cloud](https://redis.io/cloud/)
2. 创建数据库
3. 获取连接信息并**手动拼接** URL

**Redis Cloud URL 拼接方式**:

从 Redis Cloud 控制台获取：
- **Public endpoint**: 如 `redis-11157.c261.us-east-1-4.ec2.cloud.redislabs.com:11157`
- **Default user password**: 点击眼睛图标查看密码

拼接为完整 URL：
```
redis://default:你的密码@你的Public_endpoint
```

示例：
```
redis://default:your_password@redis-11157.c261.us-east-1-4.ec2.cloud.redislabs.com:11157
```

> ⚠️ **重要**: 必须使用 `redis://` 前缀的完整 URL，不能只填写 Public endpoint！

### 4.3 创建 Zilliz

1. 访问 [Zilliz Cloud](https://cloud.zilliz.com)
2. 创建集群 → 创建名为 `memsys` 的集合

> ⚠️ **重要**: 创建集合时需按以下 Schema 定义字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `id` | INT64 (主键, AutoID) | 自动生成的唯一标识 |
| `user_id` | VARCHAR(128) | 用户标识 |
| `doc_type` | VARCHAR(64) | 文档类型 |
| `content` | VARCHAR(4096) | 文本内容 |
| `embedding` | FLOAT_VECTOR(1536) | 向量嵌入 |
| `metadata_source` | VARCHAR(256) | 元数据来源 |
| `timestamp` | INT64 | Unix 时间戳 |

**索引配置**: Vector Fields的Metric Type 选择 `L2`

3. 获取 Endpoint 和 API Token

---

## 6. 步骤三：配置数据库

使用您获得的 API Key 调用配置接口：

```bash
POST /api/v1/admin/setup-db
Header: X-API-Key: <您的 API Key>

{
  "db_config": {
    "firestore_creds": { /* Firebase 服务账号 JSON 内容 */ },
    "redis_url": "redis://default:your_password@your-host.cloud.redislabs.com:port",
    "zilliz_endpoint": "https://xxx.zillizcloud.com",
    "zilliz_token": "your_zilliz_token"
  },
  "domain_schema": {}
}
```

**必填字段**:

| 字段 | 说明 |
|------|------|
| `firestore_creds` | Firebase 服务账号 JSON |
| `redis_url` | Redis 连接 URL |
| `zilliz_endpoint` | Zilliz Cloud 端点 |
| `zilliz_token` | Zilliz API Token |

**配置成功响应**:
```json
{
  "status": "success",
  "tenant_status": "active",
  "message": "数据库配置完成，租户已激活"
}
```

> 🔐 **安全提示**: 请安全存储 API Key，不要在客户端代码中暴露。

---

## 7. 日常业务对接

完成接入后，您需要在以下业务场景中与 MemSys 系统交互：

### 6.1 用户建档 / 缓存预热

此接口有两个用途：
1. **新用户建档**: 用户首次使用时创建用户档案
2. **缓存预热**: 用户进入聊天界面时预热缓存，加速首次响应

```bash
POST /api/v1/user/warmup
Header: X-API-Key: <您的 API Key>

{
  "user_id": "user_001",
  "initial_biz_data": {
    "nickname": "Alice",
    "gender": "Female",
    "age": 25,
    "location": "Shanghai"
  }
}
```

**响应说明**:

| status | 含义 |
|--------|------|
| `success` | 新用户创建成功 |
| `cached` | 老用户缓存预热成功 |

> 💡 **性能优化**: 建议在用户进入聊天界面时异步调用此接口预热缓存，这样用户发送第一条消息时 `/memory/context` 接口可直接命中缓存，响应更快。

**initial_biz_data 字段说明**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `nickname` | string | ✅ | 用户昵称 |
| `gender` | string | ❌ | "Male" / "Female" / "Other" |
| `age` | number | ❌ | 年龄 |
| `location` | string | ❌ | 城市或地区 |
| `height` | string | ❌ | 身高，如 "165cm" |
| `weight` | string | ❌ | 体重，如 "52kg" |
| `birthday` | string | ❌ | 生日，如 "2001-03-15" |
| `occupation` | string | ❌ | 职业 |
| `language` | string | ❌ | 语言偏好，如 "zh-CN" |

### 6.2 用户数据变更

**触发时机**: 用户在 App 中主动修改个人资料时（如体重、昵称、偏好等）

**操作步骤**:

**1. 更新 Firestore**

直接调用 Firestore API 更新用户文档中的字段：

```python
from firebase_admin import firestore

db = firestore.client()
user_ref = db.collection('users').document('user_001')

# 更新基础信息
user_ref.update({
    'sys_core.profile.basic_info.weight': '55kg',
    'sys_core.profile.basic_info.height': '166cm'
})

# 更新业务数据
user_ref.update({
    'domain_data.health.sleep.duration': '8h'
})
```

**2. 清除 Redis 缓存**

缓存 Key 格式：
```
memsys:{client_id}:{user_id}:profile
```

示例代码：
```python
import redis
r = redis.from_url("redis://default:your_password@your-host.cloud.redislabs.com:port")

# 清除单个用户缓存
r.delete("memsys:your_client_id:user_001:profile")
```

> ⚠️ **重要**: 更新 Firestore 后必须清除 Redis 缓存，否则 AI 对话时读取的可能是旧数据！

### 6.3 用户注销

**触发时机**: 用户主动注销账号时

```bash
POST /api/v1/user/reset
Header: X-API-Key: <您的 API Key>

{ "user_id": "user_001" }
```

> ⚠️ 此操作将删除该用户在 Firestore、Redis、Zilliz 中的所有数据

### 6.4 AI 对话

用户与 AI 对话时，请调用 **智能体**。智能体会自动处理：
- 读取用户记忆
- 生成个性化回复
- 保存对话记忆

---

## 8. 配置详解

### 8.1 domain_schema（业务数据结构）

定义您的业务数据结构，用于指导 AI 提取和存储信息，由您维护，支持后续业务灵活扩展。

> ⚠️ **注意**: 更新 `domain_schema` 后，**老用户不会自动获得新字段**。新字段仅在新用户建档时自动生成，老用户会在后续业务触发时自动更新。

```json
{
  "health": {
    "sleep": { "duration": "string", "quality_score": "number" },
    "stress": { "level": "number", "status": "string" }
  },
  "preferences": {
    "food": { "likes": "array", "dislikes": "array" }
  }
}
```

### 8.2 更新配置

支持两种更新模式：

| 模式 | `replace` 参数 | 说明 |
|------|---------------|------|
| **增量合并**（默认） | `false` 或不传 | 新增/修改字段，支持 `__DELETE__` 删除 |
| **全量替换** | `true` | 完全覆盖整个配置块 |

**增量合并操作**:

| 操作 | 方式 |
|------|------|
| 新增字段 | 直接传入新字段 |
| 修改字段 | 传入同名字段，覆盖原有值 |
| 删除字段 | 传入 `"字段名": "__DELETE__"` |

**增量合并示例**:
```bash
POST /api/v1/system/config
Header: X-API-Key: <您的 API Key>

{
  "domain_schema": {
    "health": {
      "stress": { "level": "number" }
    },
    "preferences": "__DELETE__"
  }
}
```

**全量替换示例**:
```bash
POST /api/v1/system/config
Header: X-API-Key: <您的 API Key>

{
  "domain_schema": {
    "health": {
      "heart_rate": { "value": "number" },
      "blood_oxygen": { "value": "number" }
    }
  },
  "replace": true
}
```

> 💡 **说明**: `domain_schema` 只定义业务数据**结构**（有哪些字段），实际的数据值由您直接操作 Firestore 管理。

---


## 9. 常见问题

### Q: 调用接口返回 CONFIG_001 错误

**原因**: 数据库未配置  
**解决**: 请先调用 `/admin/setup-db` 完成数据库配置

### Q: 用户数据更新后，AI 对话中没有体现

**原因**: Redis 缓存未清除  
**解决**: 更新 Firestore 后，记得直接操作 Redis 清除缓存

### Q: 如何获取 Dify 智能体调用方式

**解决**: 请联系您的 MemSys 对接人员

---

## 客户接口汇总

| 接口 | 功能 | 触发时机 |
|------|------|----------|
| `POST /api/v1/admin/setup-db` | 配置数据库 | 首次接入 |
| `POST /api/v1/system/config` | 更新业务配置 | 配置变更时 |
| `POST /api/v1/user/warmup` | 用户建档 | 用户首次使用 |
| `POST /api/v1/user/reset` | 删除用户数据 | 用户注销 |

---

## 联系我们

如有问题，请联系您的 MemSys 对接人员。
