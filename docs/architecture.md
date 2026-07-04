# 系统设计说明

## 总体架构

```text
浏览器 Vue 前端
        |
        v
FastAPI 后端
        |
        |-- 用户认证与权限控制
        |-- 知识库管理
        |-- 文档解析与切片
        |-- 多用户多会话
        |-- RAG 问答服务
        |
        v
LangChain
        |
        |-- OpenAI-compatible ChatModel
        |-- OpenAI-compatible Embeddings
        |-- Chroma Vector Store
        |
        v
阿里云百炼 DashScope API
```

## RAG 流程

```text
用户提问
  -> 向量检索相关知识片段
  -> 构造包含引用片段的 Prompt
  -> 调用 Qwen 模型生成回答
  -> 保存用户消息、AI 消息、引用片段
  -> 前端展示答案和引用来源
```

## 权限规则

- `admin` 用户可以访问知识库管理。
- 普通用户只能访问问答、会话历史和修改密码。
- 每个用户只能查看自己的会话。

## 无 Docker 设计

考虑到镜像下载不稳定，本项目默认采用本机直接运行方式：

- FastAPI 直接通过 Uvicorn 启动
- Vue 通过 Vite 启动
- SQLite 保存业务数据
- Chroma 保存向量数据

论文中可以说明系统预留企业级升级路径：

- SQLite -> PostgreSQL
- Chroma -> pgvector / Milvus / Qdrant
- 单机运行 -> 多服务部署
