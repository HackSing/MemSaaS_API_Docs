# MemSaaS 文档中心

> 专为 AI Agent 打造的通用记忆层中间件

---

## 按角色阅读

### 👔 产品经理 / 业务决策者

了解 MemSaaS 能做什么、解决什么问题：

👉 **[产品概览](product_overview.md)** - 核心能力、使用场景、业务价值

---

### 💻 开发者 / 技术团队

完成技术接入和日常开发：

| 文档 | 说明 |
|------|------|
| [接入指南](integration_guide.md) | 从 0 到 1 完成接入，含客户职责概览 |
| [API 参考](api_reference.md) | 详细 API 规范 |
| [客户数据管理](customer_data_guide.md) | 业务数据管理、Firestore 操作 |
| [错误码](error_codes.md) | 错误处理指南 |

---

## 核心能力一览

| 能力 | 描述 |
|------|------|
| **长期记忆** | 基于向量数据库的历史记忆语义搜索 |
| **短期记忆** | 毫秒级热点数据访问 |
| **用户画像** | 用户偏好、特征、状态的结构化存储 |
| **自动提取** | 基于 AI 的对话关键信息自动提取 |
| **业务数据** | 支持客户自定义数据结构，灵活扩展 |

---

## SDK

- [Python SDK](sdk/memsys_sdk.py)
- [JavaScript SDK](sdk/memsys-sdk.js)

---

## 示例

- [健康管理配置示例](examples/domain_schema_health.json)

---

**版本**: 1.3.0
