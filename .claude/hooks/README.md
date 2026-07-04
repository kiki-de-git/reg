# Claude Hooks

本目录只保留一个必要 hook：

- `user_prompt_submit.ps1`
  - 触发时机：用户提交 prompt。
  - 作用：如果用户提到“提交 / commit / 存档 / Git”，向上下文追加提醒，要求先走 `gitcommit-agent`。

已删除的冗余内容：

- `session_start` hook：每次会话启动都提醒，比较打扰。
- Python 备用 hook：Windows 下编码容易出问题，保留 PowerShell 版本即可。

配置位置：

```text
D:\Reg\.claude\settings.json
```
