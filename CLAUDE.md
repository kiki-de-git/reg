# 电商知识库问答系统

## 项目概述

这是一个面向毕业设计的 RAG 企业级知识库问答系统。用户通过浏览器进行知识库问答，管理员维护商品资料、尺码推荐、颜色搭配、洗涤养护、售后政策等知识库内容。

## 技术栈

| 模块 | 选型 |
| --- | --- |
| 后端 | FastAPI、SQLAlchemy、Pydantic、LangChain |
| 前端 | Vue 3、Vite、Element Plus、Pinia |
| 模型 | 阿里云百炼 DashScope OpenAI-compatible API |
| 向量/检索 | DashScope Embedding + SQLite 存储向量 + Python 余弦相似度 |
| 测试 | Pytest、FastAPI TestClient、Vitest、jsdom |
| 启动 | `start.bat`、`stop.bat` |

## 核心功能

- 用户注册、登录、修改密码
- 管理员账号：`admin / 123456`
- 管理员知识库管理、文件导入、文档切片
- 多用户多会话问答
- 历史会话恢复与删除
- RAG 引用展示：来源文件、片段内容、相关度
- 无知识库命中时允许模型通用回答，并标注未引用知识库

## 项目结构

```text
D:\Reg
├── backend                 # FastAPI 后端
│   ├── app
│   │   ├── api             # 路由与依赖
│   │   ├── core            # 配置、安全
│   │   ├── db              # 数据库初始化与连接
│   │   ├── models          # SQLAlchemy 模型
│   │   ├── schemas         # Pydantic schema
│   │   └── services        # RAG、文档解析、模型调用
│   ├── tests               # Pytest
│   └── run.py
├── frontend                # Vue 前端
│   ├── src
│   │   ├── api
│   │   ├── components
│   │   ├── router
│   │   ├── stores
│   │   └── views
│   └── package.json
├── .claude                 # agents、skills、hooks 配置
├── .githooks               # 可选 Git hooks
├── start.bat
└── stop.bat
```

## AI 协作规则

本项目用户是编程小白。遇到重要技术决策时，先用通俗语言解释方案与取舍，再执行。涉及以下事项时尤其要说明原因：

- 模型供应商、Embedding、Rerank、向量库等 AI 技术选型
- 后端框架、数据库、认证、安全策略
- 前端 UI 组件、页面结构、交互方式
- 启动脚本、依赖安装、环境变量配置

## 安全规则

- 不要打印或提交 `backend/.env` 中的真实 API Key。
- 不要把 `DASHSCOPE_API_KEY` 写进源码、测试、文档示例。
- 默认管理员密码只用于毕业设计演示，正式部署应修改。
- 文件上传必须限制后缀并存储到受控目录。
- 问答引用必须来自检索结果，不能伪造引用。

## 常用命令

```powershell
# 后端测试
cd D:\Reg\backend
.\.venv\Scripts\python.exe -m pytest

# 前端测试
cd D:\Reg\frontend
npm test -- --run

# 前端构建
cd D:\Reg\frontend
npm run build

# 启动项目
D:\Reg\start.bat
```
