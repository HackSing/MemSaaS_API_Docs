# MemSaaS 错误码规范

> **版本**: 1.0.0

---

## 错误响应格式

所有错误响应遵循以下标准格式：

```json
{
  "error_code": "AUTH_001",
  "message": "Invalid API Key",
  "message_cn": "API Key 无效",
  "details": {}
}
```

| 字段 | 描述 |
|------|------|
| `error_code` | 唯一错误标识 |
| `message` | 英文错误信息 |
| `message_cn` | 中文错误信息 |
| `details` | 附加上下文（可选）|

---

## 错误码分类

| 前缀 | 类别 | HTTP 状态码 |
|------|------|-------------|
| `AUTH_` | 认证错误 | 401, 403 |
| `PARAM_` | 参数验证 | 400 |
| `USER_` | 用户相关 | 404, 409 |
| `SYS_` | 系统错误 | 500, 503 |

---

## 认证错误 (AUTH_)

| 错误码 | HTTP | 信息 | 解决方案 |
|--------|------|------|----------|
| `AUTH_001` | 401 | API Key 无效 | 检查 API Key 是否正确 |
| `AUTH_002` | 401 | API Key 已过期 | 联系 MemSys 团队续期 |
| `AUTH_003` | 401 | 缺少 API Key | 添加 `X-API-Key` 请求头 |
| `AUTH_004` | 403 | 权限不足 | 检查 API Key 是否有相应权限 |

### 示例

```json
{
  "error_code": "AUTH_001",
  "message": "Invalid API Key",
  "message_cn": "API Key 无效",
  "details": {
    "provided_key_prefix": "ms_abc..."
  }
}
```

---

## 参数错误 (PARAM_)

| 错误码 | HTTP | 信息 | 解决方案 |
|--------|------|------|----------|
| `PARAM_001` | 400 | 缺少必填参数 | 检查必填字段 |
| `PARAM_002` | 400 | 参数格式错误 | 检查数据类型 |
| `PARAM_003` | 400 | 参数值超出范围 | 检查值约束 |
| `PARAM_004` | 400 | JSON 格式无效 | 验证 JSON 语法 |

### 示例

```json
{
  "error_code": "PARAM_001",
  "message": "Missing Required Parameter",
  "message_cn": "缺少必填参数",
  "details": {
    "missing_fields": ["user_id"]
  }
}
```

---

## 用户错误 (USER_)

| 错误码 | HTTP | 信息 | 解决方案 |
|--------|------|------|----------|
| `USER_001` | 404 | 用户不存在 | 先调用 warmup 接口 |
| `USER_002` | 409 | 用户已存在 | 使用现有用户或选择新 ID |
| `USER_003` | 400 | 用户 ID 格式无效 | 使用字母、数字和下划线 |

### 示例

```json
{
  "error_code": "USER_001",
  "message": "User Not Found",
  "message_cn": "用户不存在",
  "details": {
    "user_id": "user_999",
    "suggestion": "请先调用 /api/v1/user/warmup"
  }
}
```

---

## 系统错误 (SYS_)

| 错误码 | HTTP | 信息 | 解决方案 |
|--------|------|------|----------|
| `SYS_001` | 500 | 数据库连接失败 | 重试或联系支持 |
| `SYS_002` | 500 | AI 服务异常 | 使用指数退避重试 |
| `SYS_003` | 503 | 服务暂时不可用 | 等待后重试 |
| `SYS_004` | 429 | 请求频率超限 | 降低请求频率 |
| `SYS_005` | 500 | 内部服务器错误 | 联系支持并提供请求 ID |

### 示例

```json
{
  "error_code": "SYS_004",
  "message": "Rate Limit Exceeded",
  "message_cn": "请求频率超限",
  "details": {
    "limit": "300 req/min",
    "retry_after": 60
  }
}
```

---

## 错误处理最佳实践

### 1. 重试策略

对于临时错误（`SYS_001`, `SYS_002`, `SYS_003`），实现指数退避重试：

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
def call_memsys_api():
    # 您的 API 调用
    pass
```

### 2. 错误日志

始终记录完整的错误响应用于调试：

```python
import logging

logger = logging.getLogger("memsys")

try:
    response = memsys_client.get_context(user_id, query)
except MemSysError as e:
    logger.error(f"MemSys API 错误: {e.error_code} - {e.message}", extra={
        "error_code": e.error_code,
        "details": e.details
    })
```

### 3. 用户友好消息

将错误码映射为用户友好消息：

```python
USER_MESSAGES = {
    "AUTH_001": "服务配置错误，请联系客服。",
    "USER_001": "请先完善您的个人资料。",
    "SYS_003": "服务繁忙，请稍后再试。"
}
```

---

## 参见

- [API 参考](api_reference.md)
- [Python SDK](sdk/memsys_sdk.py)
- [JavaScript SDK](sdk/memsys-sdk.js)
