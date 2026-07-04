# Git Hooks

This directory contains the migrated commit guard hook, adapted from
`D:\vibecoding\黑马记账APP` for the current ecommerce RAG knowledge-base project.

Enable it with:

```powershell
git config core.hooksPath .githooks
```

Before allowing `git commit`, the hook checks:

- `.claude/pass/tester.json`
- `.claude/pass/quality.json`

Both files must exist, be fresh, and have `status = pass`.
