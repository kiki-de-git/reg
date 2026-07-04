---
name: test
description: 为当前电商 RAG 知识库系统创建单元测试、执行测试、生成测试报告。
---

当用户输入 `/test` 或要求创建/运行/修复测试时使用。

## 1. 判断用户意图

| 用户说法 | 操作 |
| --- | --- |
| 创建测试、写测试、加测试 | 补测试后运行 |
| 跑测试、执行测试、检查测试 | 运行现有测试 |
| 只说 test | 运行后端测试、前端测试、前端构建 |

## 2. 测试范围

### 后端

- 目录：`backend/tests/`
- 框架：`pytest`、FastAPI `TestClient`
- 数据库：使用测试库，不能污染 `backend/storage/app.db`
- 外部服务：默认 mock LLM、Embedding、DashScope API

适合测试：

- 注册、登录、改密码
- 管理员权限
- 知识库上传、切片列表
- 会话创建、查询、删除
- RAG fallback、引用过滤、身份问题路由

### 前端

- 目录：优先放在被测模块旁边，如 `frontend/src/stores/auth.test.js`
- 框架：Vitest + jsdom
- Mock：Axios、localStorage、路由、Element Plus 弹窗

适合测试：

- auth store 登录/退出
- API 封装
- 会话删除交互
- 权限路由守卫

## 3. 命令

后端：

```powershell
cd D:\Reg\backend
.\.venv\Scripts\python.exe -m pytest
```

前端：

```powershell
cd D:\Reg\frontend
npm test -- --run
```

前端构建：

```powershell
cd D:\Reg\frontend
npm run build
```

## 4. 报告

向用户用人话说明：

- 通过了多少项。
- 是否有 warning，warning 是否影响使用。
- 如果失败，失败在哪个文件、原因是什么、已修复什么。

## 5. 失败处理

1. 判断是产品代码、测试代码、环境还是依赖问题。
2. 做最小修复。
3. 先跑相关测试。
4. 最后跑全量测试与构建。
