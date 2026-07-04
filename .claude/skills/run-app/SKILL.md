---
name: run-app
description: 启动当前电商 RAG 知识库问答系统。
---

当用户输入 `/run-app` 或要求启动项目时使用。

## 推荐方式

小白用户优先使用：

```text
D:\Reg\start.bat
```

该脚本会：

- 启动 FastAPI 后端：`http://127.0.0.1:8000`
- 启动 Vue 前端：`http://127.0.0.1:5173`
- 等待两个服务可用后打开登录页
- 避免重复启动导致端口冲突

关闭项目：

```text
D:\Reg\stop.bat
```

## 手动启动

后端：

```powershell
cd D:\Reg\backend
.\.venv\Scripts\python.exe run.py
```

前端：

```powershell
cd D:\Reg\frontend
npm run dev
```

## 启动检查

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/health
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5173/login
```

## 常见问题

- “无法连接后端服务”：后端 8000 未启动或还没启动完成。
- “端口已占用”：通常是已经启动过，不需要重复双击。
- “DASHSCOPE_API_KEY 未配置”：检查 `backend/.env`。
- 登录失败：确认后端健康检查通过，再用 `admin / 123456` 登录。
