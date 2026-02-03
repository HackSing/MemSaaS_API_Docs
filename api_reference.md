# MemSaaS API 参考手册

> **版本**: 1.3.0  
> **基础地址**: `https://memsys-api-1076113452918.us-central1.run.app`

---

## 目录

1. [认证](#1-认证)
2. [配置数据库 API](#2-配置数据库-api)
3. [用户建档 API](#3-用户建档-api)
4. [用户重置 API](#4-用户重置-api)
5. [更新配置 API](#5-更新配置-api)

---

## 1. 认证

所有 API 请求都需要在请求头中携带 API Key。

### 请求头格式

```http
X-API-Key: YOUR_API_KEY
```

### 错误响应

```json
{
  "error_code": "AUTH_001",
  "message": "Invalid API Key",
  "message_cn": "API Key 无效"
}
```

---

## 2. 配置数据库 API

完成数据库配置，激活租户。

### 端点

```http
POST /api/v1/admin/setup-db
```

### 调用时机

- 首次接入时，完成数据库资源配置

### 请求体

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| `db_config` | object | ✅ | 数据库配置 |
| `domain_schema` | object | ❌ | 业务数据结构 |
| `webhook_config` | object | ❌ | Webhook 回调配置 |

### db_config 字段

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| `firestore_creds` | object | ✅ | Firebase 服务账号 JSON |
| `redis_url` | string | ✅ | Redis 连接 URL |
| `zilliz_endpoint` | string | ✅ | Zilliz Cloud 端点 |
| `zilliz_token` | string | ✅ | Zilliz API Token |
| `zilliz_database` | string | ❌ | Zilliz 数据库名 (默认: `default`) |
| `zilliz_collection` | string | ❌ | Zilliz 集合名 (默认: `memsys`) |

### 请求示例

```json
{
  "db_config": {
    "firestore_creds": {
      "type": "service_account",
      "project_id": "your-project",
      "private_key": "...",
      "client_email": "..."
      ...
    },
    "redis_url": "redis://default:your_password@your-host.cloud.redislabs.com:port",
    "zilliz_endpoint": "https://xxx.zillizcloud.com",
    "zilliz_token": "your_token"
  },
  "domain_schema": {},
  "webhook_config": {
    "memory_process_callback": "https://your-server.com/callback",
    "secret": "your_webhook_secret"
  }
}
```

### 响应

```json
{
  "status": "success",
  "client_id": "your_company",
  "tenant_status": "active",
  "message": "数据库配置完成，租户已激活"
}
```

---

## 3. 用户建档 / 缓存预热 API

为新用户创建用户档案，或为已有用户预热缓存。

### 端点

```http
POST /api/v1/user/warmup
```

### 调用时机

- 用户首次使用您的 App 时（创建档案）
- 用户进入聊天界面时（预热缓存，加速首次响应）
- 用户注册完成后

### 请求体

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| `user_id` | string | ✅ | 用户唯一标识 |
| `initial_biz_data` | object | ❌ | 初始用户数据 |

### initial_biz_data 字段规范

| 字段 | 类型 | 必填 | 描述 |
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

### 请求示例

```json
{
  "user_id": "user_001",
  "initial_biz_data": {
    "nickname": "Alice",
    "gender": "Female",
    "age": 25,
    "location": "Shanghai",
    "height": "165cm",
    "weight": "52kg",
    "birthday": "2001-03-15",
    "occupation": "Designer",
    "language": "zh-CN"
  }
}
```

### 响应

**新用户创建成功**:
```json
{
  "status": "success",
  "user_id": "user_001"
}
```

**老用户缓存预热成功**:
```json
{
  "status": "cached",
  "message": "User exists, cache warmed up",
  "user_id": "user_001",
  "ttl": 3600
}
```

> 💡 **性能优化**: 在用户进入聊天界面时调用此接口，可预热 Redis 缓存，使后续 `/memory/context` 调用更快。

---

## 4. 用户重置 API

删除用户的所有记忆数据。

### 端点

```http
POST /api/v1/user/reset
```

### 调用时机

- 用户请求删除数据时（GDPR/CCPA 合规）
- 用户账户被删除时

### 请求体

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| `user_id` | string | ✅ | 用户标识 |

### 请求示例

```json
{
  "user_id": "user_001"
}
```

### 响应

```json
{
  "status": "success",
  "user_id": "user_001",
  "details": {
    "firestore": "deleted",
    "redis": "deleted",
    "zilliz": "deleted"
  }
}
```

> ⚠️ **警告**: 此操作不可逆。所有用户数据将被永久删除。

---

## 5. 更新配置 API

自助更新业务配置。

### 端点

```http
POST /api/v1/system/config
```

### 调用时机

- 需要新增、修改或删除业务数据结构字段时

### 请求体

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| `domain_schema` | object | ❌ | 业务数据结构 |
| `prompt_config` | object | ❌ | 场景化读取配置 |
| `replace` | boolean | ❌ | 更新模式：`true`=全量替换，`false`=增量合并（默认） |

### 更新模式

| 模式 | `replace` 值 | 说明 |
|------|--------------|------|
| 增量合并 | `false`（默认） | 新增/修改字段，支持 `__DELETE__` 删除 |
| 全量替换 | `true` | 完全覆盖整个配置块 |

### 请求示例

**增量合并（默认）- 新增字段**:
```json
{
  "domain_schema": {
    "health": {
      "stress": { "level": "number", "status": "string" }
    }
  }
}
```

**增量合并 - 删除字段**:
```json
{
  "domain_schema": {
    "preferences": "__DELETE__"
  }
}
```

**全量替换**:
```json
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

### 响应

```json
{
  "status": "success",
  "client_id": "your_company",
  "mode": "replace",
  "updated_fields": ["domain_schema"],
  "message": "Configuration replaced successfully."
}
```

> 💡 **说明**: `domain_schema` 只定义业务数据**结构**，实际的数据值由您直接操作 Firestore 管理。

---

## 参见

- [接入指南](integration_guide.md)
- [domain_data 管理指南](domain_data_guide.md)
- [数据操作指南](data_access_guide.md)
- [错误码](error_codes.md)
