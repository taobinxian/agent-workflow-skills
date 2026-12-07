---
name: mr-only-skill
description: Use when the user explicitly asks to submit/commit code, create a merge request or pull request, and merge it, including Chinese requests such as "提交代码 & 创建MR & 合并MR"; do not use for deployment requests.
---

# MR-ONLY-SKILL

## Scope

Use this only for the commit -> create MR/PR -> merge MR/PR flow.

Do not deploy. Do not run `make deploy`. Do not add deployment work unless the user separately asks for it after the MR is merged.

## Required Gates

1. Read repo instructions before acting: root `AGENTS.md`, `CLAUDE.md`, and nearest nested `AGENTS.md` for touched files.
2. Confirm the current branch is not `main` or `master`. If it is, stop and create/use a dedicated worktree feature branch according to repo rules.
3. Inspect `git status --short --branch` and `git diff --name-only`.
4. Remove or ignore temporary demo artifacts. Stage only intentional source, test, config, or documentation files. Do not use `git add .` when generated caches, build output, demo PPTX/PNG/HTML, `node_modules`, `.pytest_cache`, or `__pycache__` are present.
5. Sync the latest target branch before final verification:
   - If dirty, stash local changes with a clear message.
   - `git fetch origin main`
   - `git merge --no-edit origin/main`
   - Pop the stash and resolve conflicts if needed.
6. Run the relevant verification commands after the latest main merge. If tests fail, fix or report; do not commit/MR/merge failing code.
7. If the repo used OpenSpec for this change, archive the OpenSpec change before commit and include archive/spec updates in the same commit.

## Commit

1. Stage only the reviewed file list:
   ```bash
   git add path/to/file1 path/to/file2
   git diff --cached --stat
   git diff --cached --check
   ```
2. Commit only after the user explicitly requested commit/submission:
   ```bash
   git commit -m "feat(scope): 中文摘要"
   ```
3. Use the repo's required conventional format. Follow the repository's MR title and commit message language conventions.

## Push And MR

1. Push the feature branch:
   ```bash
   git push -u origin "$(git branch --show-current)"
   ```
2. Detect hosting:
   - Codeup/Yunxiao remote: use `~/.agents/skills/codeup/scripts/codeup_client.py`.
   - GitHub remote: use `gh pr create` or the GitHub connector if available.
3. Create the MR/PR into `main` with a conventional Chinese title, for example:
   ```text
   feat(api): 优化数字资产 PPTX 导出
   ```
4. MR body must include:
   - Summary of changed behavior
   - Verification commands and results
   - Explicit note that deployment was not run

## Merge

1. Before merging, fetch MR status if the host supports it.
2. Merge only the MR/PR just created for the current branch.
3. Prefer the repository's normal merge method:
   - Codeup: `merge-mr --merge-type rebase` unless repo convention says otherwise.
   - GitHub: use the repo's configured merge strategy.
4. After a successful merge, clean up the corresponding git worktree when the repo instructions require it. Do not remove the worktree if merge failed or the MR remains open.

## Failure Rules

- If the branch is behind `origin/main`, sync before verification and commit.
- If conflicts appear, resolve them and rerun verification.
- If temporary artifacts are found in the diff or staged set, unstage/remove them before commit.
- If the remote tool lacks credentials or repository id, stop with the exact missing prerequisite.
- If any required check fails, do not create or merge the MR.
