---
name: security-audit
description: 安全审计 — 检查 FastAPI、Vue、LangChain RAG 项目的密钥、权限、上传、检索和配置风险。
---

当用户输入 `/security-audit` 或要求安全检查时使用。

## 检查清单

### 1. 敏感信息泄露

重点检查：

- `DASHSCOPE_API_KEY`
- `LLM_BASE_URL`
- `SECRET_KEY`
- JWT token
- 数据库连接串

搜索范围：

```text
backend/app
frontend/src
scripts
README.md
CLAUDE.md
.claude
```

排除但要确认不被提交：

```text
backend/.env
backend/storage
backend/.venv
frontend/node_modules
frontend/dist
```

### 2. 认证与权限

检查：

- 登录失败是否返回统一错误。
- 管理员接口是否使用 `require_admin`。
- 普通用户是否不能打开知识库管理接口。
- 会话查询、删除是否按 `current_user.id` 隔离。

### 3. 文件上传安全

检查：

- 上传后缀是否白名单限制。
- 文件是否写入受控目录。
- 是否防止路径穿越。
- 文档解析异常是否不会暴露敏感栈信息给前端。

### 4. RAG 引用安全

检查：

- 回答中的引用是否来自真实检索片段。
- 无引用回答是否标注“未引用知识库”。
- 检索是否按用户选择的知识库过滤。
- 是否存在把系统提示词或 API key 写入知识库的风险提醒。

### 5. 前端安全

检查：

- 是否使用 `v-html` 渲染模型输出。
- token 是否只保存在本地演示用途，是否有说明生产环境风险。
- 接口错误是否不会泄露密钥。

## 推荐命令

```powershell
rg -n "(sk-|DASHSCOPE_API_KEY|api[_-]?key|secret|token|password)" D:\Reg -g "!backend/.env" -g "!backend/.venv/**" -g "!frontend/node_modules/**" -g "!frontend/dist/**"
rg -n "v-html|innerHTML|dangerouslySetInnerHTML" D:\Reg\frontend\src
rg -n "require_admin|get_current_user|knowledge_base_id|conversation_id" D:\Reg\backend\app
```

## 报告格式

```text
## 安全审计报告

### 总览
- 严重：X
- 需改进：X
- 通过：X

### 严重问题
| 位置 | 风险 | 修复建议 |

### 需改进
| 位置 | 问题 | 建议 |

### 已通过
| 检查项 | 结果 |
```
