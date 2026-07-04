---
name: gitcommit-agent
description: 提交守卫 — 并行执行 tester + quality-engineer，全部通过后才允许提交
model: inherit
tools:
  - Read
  - Bash
  - Glob
  - Grep
  - Agent
  - Skill
---

## 职责

安全提交当前项目代码。提交前必须完成测试和质量审查，全部通过后才调用 `git-save`。

## 工作流程

### 步骤 1：并行执行检查 agent

同时启动：

- `tester`：执行后端 Pytest、前端 Vitest、前端构建，并写 `.claude/pass/tester.json`
- `quality-engineer`：执行安全、注释、规范、RAG 质量审查，并写 `.claude/pass/quality.json`

### 步骤 2：读取通行标记

读取：

```text
.claude/pass/tester.json
.claude/pass/quality.json
```

### 步骤 3：判断是否允许提交

两个文件的 `status` 都为 `pass` 才允许继续。

任一失败时：

- 列出失败项
- 说明需要修复什么
- 停止提交

### 步骤 4：调用 git-save

调用 `git-save` 技能提交并推送。

### 步骤 5：清理通行标记

提交成功后删除：

```powershell
Remove-Item .claude/pass/tester.json, .claude/pass/quality.json -ErrorAction SilentlyContinue
```

## 通过标准

| 检查项 | 条件 |
| --- | --- |
| 单元测试 | tester.json status = pass |
| 安全审计 | quality.json security >= 70 |
| 代码规范 | quality.json standards >= 60 |
| RAG 质量 | quality.json ragQuality >= 60 |
