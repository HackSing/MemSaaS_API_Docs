# 客户数据管理指南

> **版本**: 1.0.0  
> **更新日期**: 2026-01-27

---

## 目录

1. [概述](#1-概述)
2. [用户基础信息管理](#2-用户基础信息管理)
3. [业务数据管理](#3-业务数据管理)
4. [配置更新](#4-配置更新)
5. [完整操作流程](#5-完整操作流程)

---

## 1. 概述

本指南说明客户需要管理的数据范围和操作方式。

### 1.1 职责分工

| 数据类型 | MemSaaS 负责 | 客户负责 |
|----------|--------------|----------|
| **AI 记忆提取** | ✅ 自动处理 | ❌ 无需操作 |
| **记忆存储与检索** | ✅ 自动处理 | ❌ 无需操作 |
| **用户基础信息** | ❌ | ✅ 创建和更新 |
| **业务数据 (domain_data)** | ❌ | ✅ 创建和更新 |
| **数据结构 (domain_schema)** | ❌ | ✅ 定义和维护 |

### 1.2 客户可管理的数据

| 路径 | 说明 |
|------|------|
| `sys_core.profile.basic_info.*` | 用户基础信息（昵称、年龄等） |
| `domain_data.*` | 您的业务数据 |

> ⚠️ **重要**: 直接修改 Firestore 后，必须清除 Redis 缓存，否则 AI 对话时读取的可能是旧数据。

---

## 2. 用户基础信息管理

### 2.1 可编辑字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `nickname` | string | 用户昵称 |
| `gender` | string | "Male" / "Female" / "Other" |
| `age` | number | 年龄 |
| `location` | string | 城市或地区 |
| `height` | string | 身高，如 "165cm" |
| `weight` | string | 体重，如 "52kg" |
| `birthday` | string | 生日，如 "2001-03-15" |
| `occupation` | string | 职业 |
| `language` | string | 语言偏好，如 "zh-CN" |

### 2.2 更新示例

**Python**:
```python
from firebase_admin import firestore

db = firestore.client()
user_ref = db.collection('users').document('user_001')

# 更新用户资料
user_ref.update({
    'sys_core.profile.basic_info.weight': '55kg',
    'sys_core.profile.basic_info.height': '166cm'
})
```

**JavaScript**:
```javascript
const admin = require('firebase-admin');
const db = admin.firestore();

const userRef = db.collection('users').doc('user_001');
await userRef.update({
  'sys_core.profile.basic_info.weight': '55kg'
});
```

---

## 3. 业务数据管理

### 3.1 数据层级

| 层级 | 配置项 | 作用 | 存储位置 |
|------|--------|------|----------|
| **租户级** | `domain_schema` | 定义数据**结构模板** | MemSaaS |
| **租户级** | `prompt_config` | 定义不同场景取哪些字段 | MemSaaS |
| **用户级** | `domain_data` | 每个用户的**实际数据** | 客户 Firestore |

### 3.2 新用户 vs 老用户

| 场景 | 处理方式 |
|------|----------|
| **新用户** | 调用 `/api/v1/user/warmup` 时，系统根据 `domain_schema` 自动生成 `domain_data` 结构 |
| **老用户** | 更新 `domain_schema` 后，老用户**不会自动获得新字段**，需客户通过代码更新 Firestore |

### 3.3 更新 domain_data 示例

**Python**:
```python
user_ref = db.collection('users').document('user_001')

# 更新业务数据
user_ref.update({
    'domain_data.health.sleep.duration': '8h',
    'domain_data.health.stress.level': 45
})
```

**JavaScript**:
```javascript
await userRef.update({
  'domain_data.health.sleep.duration': '8h',
  'domain_data.health.stress.level': 45
});
```

### 3.4 清除 Redis 缓存

> ⚠️ **必须步骤**：更新 Firestore 后，必须清除 Redis 缓存！

缓存 Key 格式：
```
memsys:{client_id}:{user_id}:profile
```

**Python**:
```python
import redis
r = redis.from_url("redis://default:your_password@your-host.cloud.redislabs.com:port")

# 清除单个用户缓存
r.delete("memsys:your_client_id:user_001:profile")
```

**JavaScript**:
```javascript
const Redis = require('ioredis');
const redis = new Redis('redis://...');

await redis.del('memsys:your_client_id:user_001:profile');
```

---

## 4. 配置更新

### 4.1 domain_schema（业务数据结构）

定义您的业务数据结构，用于指导 AI 提取和存储信息。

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

### 4.2 更新模式

支持两种更新模式：

| 模式 | `replace` 参数 | 说明 |
|------|---------------|------|
| **增量合并**（默认） | `false` 或不传 | 新增/修改字段，支持 `__DELETE__` 删除 |
| **全量替换** | `true` | 完全覆盖整个配置块 |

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
      "heart_rate": { "value": "number" }
    }
  },
  "replace": true
}
```

### 4.3 prompt_config（场景化读取配置）

控制不同场景下取哪些业务数据进入 Prompt：

```json
{
  "prompt_config": {
    "health_chat": {
      "physiological_status": ["radiance", "glycometabolism"],
      "health_alerts": "*"
    },
    "default": "*"
  }
}
```

| 值 | 含义 |
|---|---|
| `"*"` | 取该模块全部字段 |
| `["field1", "field2"]` | 只取指定字段 |
| 场景级 `"*"` | 返回全部 `domain_data` |

---

## 5. 完整操作流程

### 5.1 用户资料变更流程

```mermaid
flowchart TD
    A[用户在 App 中修改资料] --> B[更新 Firestore]
    B --> C[清除 Redis 缓存]
    C --> D[下次 AI 对话时读取最新数据]
```

### 5.2 业务数据更新流程

```mermaid
flowchart TD
    A[业务需要新增数据字段] --> B{是否需要更新结构?}
    B -->|是| C[调用 /system/config 更新 domain_schema]
    B -->|否| D[直接更新 Firestore]
    C --> D
    D --> E[清除 Redis 缓存]
```

---

## 参见

- [接入指南](integration_guide.md)
- [API 参考](api_reference.md)
- [错误码](error_codes.md)
