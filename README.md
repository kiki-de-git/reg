# 基于 LangChain 的电商知识库问答系统

这是一个面向毕业设计的 RAG 企业级知识库问答系统骨架。系统采用浏览器前端操作，管理员维护商品知识库，普通用户进行知识库问答，并在回答中展示引用片段。

## 技术栈

- 后端：FastAPI、SQLAlchemy、LangChain
- 前端：Vue 3、Vite、Element Plus、Pinia
- 模型：阿里云百炼 DashScope OpenAI 兼容 API
- 默认本机存储：SQLite + Chroma
- 可扩展企业部署：PostgreSQL + pgvector

## 已实现功能

- 用户注册、登录、修改密码
- 初始化管理员账号：admin / 123456
- 管理员知识库创建、删除
- 管理员上传 txt、md、pdf、docx、csv、xlsx、xls 文档
- 文档解析、切片、Embedding、向量入库
- 普通用户知识库问答
- 回答展示引用片段、来源文件和相关度
- 多用户多会话
- 历史会话恢复
- 角色权限控制

## 运行方式

### 小白版：双击启动

直接双击项目根目录下的：

```text
start.bat
```

它会自动启动后端、前端，并打开登录页。

如果想关闭项目，可以双击：

```text
stop.bat
```

### 1. 后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

编辑 `backend/.env`，填入你在阿里云百炼重新生成的 Key：

```env
DASHSCOPE_API_KEY=你的新key
```

启动后端：

```powershell
python run.py
```

后端地址：

```text
http://127.0.0.1:8000
```

接口文档：

```text
http://127.0.0.1:8000/docs
```

### 2. 前端

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

前端地址：

```text
http://127.0.0.1:5173
```

## 使用流程

1. 使用 `admin / 123456` 登录。
2. 打开“知识库管理”。
3. 新增一个商品知识库。
4. 上传商品说明文档。
5. 进入“知识库问答”。
6. 选择知识库并提问。
7. 查看模型回答和引用片段。

## 安全说明

- 不要把真实 API Key 写进代码。
- 不要提交 `backend/.env`。
- 当前管理员默认密码用于毕设演示，正式部署应在首次启动后立即修改。

## 后续增强建议

- 增加流式输出
- 增加 Redis 缓存
- 增加混合检索：关键词 BM25 + 向量检索
- 增加 Rerank 重排序
- 增加商品结构化字段管理
- 增加系统调用日志和问答质量评估
- 从 SQLite + Chroma 升级为 PostgreSQL + pgvector
