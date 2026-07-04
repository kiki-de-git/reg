---
name: git-save
description: 在测试和质量检查通过后，用 Git 保存当前项目代码并推送。
---

当用户输入 `/git-save` 或要求“提交/存档代码”时使用。本项目建议优先由 `gitcommit-agent` 调用本技能。

## 前置要求

正式提交前应先存在两个通过标记：

```text
.claude/pass/tester.json
.claude/pass/quality.json
```

如果用户只是想临时查看 Git 状态，可以只运行 `git status`，不要提交。

## 步骤

### 1. 检查是否是 Git 仓库

```powershell
git rev-parse --is-inside-work-tree
```

如果当前项目还没有初始化 Git，提示用户先初始化仓库或绑定远程仓库。

### 2. 检查改动

```powershell
git status --short
```

没有改动则停止。

### 3. 安全确认

提交前检查：

- 不提交 `backend/.env`
- 不提交真实 API Key
- 不提交 `backend/storage/`
- 不提交 `frontend/node_modules/`
- 不提交 `backend/.venv/`

### 4. 提交

```powershell
git add -A
git commit -m "<提交信息>"
```

若用户未提供提交信息，使用：

```text
存档：YYYY-MM-DD HH:MM - RAG 知识库系统更新
```

### 5. 推送

有远程仓库时：

```powershell
git push
```

没有 upstream 时：

```powershell
git push -u origin <当前分支>
```

## 禁止

- 不使用 `git reset --hard`
- 不使用 `git push --force`
- 不提交 `.env` 中的真实密钥
