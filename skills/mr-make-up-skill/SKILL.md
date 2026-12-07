---
name: mr-make-up-skill
description: Use when the user explicitly asks to submit or commit code, create and merge an MR or PR, and run local container deployment with make up, including Chinese requests such as "提交代码 & 创建MR & 合并MR & make up".
---

# MR-MAKE-UP-SKILL

## Scope

Use this for the local validation release flow:

sync main -> run verification -> `make up` local containers -> commit -> create MR/PR -> merge MR/PR.

Do not run `make deploy`. Use `mr-deploy-skill` when the request says server deployment or `make deploy`.

## Required Order

1. Read repo instructions.
2. Confirm work is on a non-main feature branch/worktree.
3. Inspect `git status --short --branch` and `git diff --name-only`.
4. Remove or exclude temporary demo artifacts and generated output.
5. Sync `origin/main` before verification:
   - If dirty, stash local changes with a clear message.
   - `git fetch origin main`
   - `git merge --no-edit origin/main`
   - Pop the stash and resolve conflicts if needed.
6. Run relevant test/build verification.
7. Run local container deployment from the feature worktree:
   ```bash
   make up
   ```
   This is allowed only after the feature branch has merged latest `origin/main`, satisfying repo rules.
8. If `make up` fails, stop and fix/report. Do not commit/MR/merge failing local deployment.
9. Stage only intentional files; do not use `git add .`.
10. Commit with conventional Chinese subject.
11. Push branch.
12. Create MR/PR into `main`.
13. Merge only the MR/PR for the current branch.
14. Clean up the feature worktree after successful merge when repo instructions require it.

## MR Creation

Use the same host detection as `mr-only-skill`:

- Codeup/Yunxiao remote: `~/.agents/skills/codeup/scripts/codeup_client.py`
- GitHub remote: `gh pr create` or GitHub connector

MR body must include:

- Summary of changed behavior
- Test/build verification
- `make up` result
- Explicit note that `make deploy` was not run

## Reporting

Report:

- Commit hash
- MR/PR URL and final merged status
- Verification commands and results
- `make up` result
- Any worktree cleanup performed

## Failure Rules

- If tests fail, do not run MR steps.
- If `make up` fails, do not commit or merge.
- If MR creation or merge fails, stop and report.
- Never substitute `make deploy` for `make up`.
