---
name: mr-deploy-skill
description: Use when the user explicitly asks to submit or commit code, create and merge an MR or PR, and then deploy to the server, including Chinese requests such as "提交代码 & 创建MR & 合并MR & make deploy".
---

# MR-DEPLOY-SKILL

## Scope

Use this for the full remote release flow:

commit -> create MR/PR -> merge MR/PR -> server deployment with `make deploy`.

Do not use for local-only container deployment. Use `mr-make-up-skill` when the request says `make up` or local deployment.

## MR Flow

Follow `mr-only-skill` completely:

1. Read repo instructions.
2. Confirm work is on a non-main feature branch/worktree.
3. Inspect `git status --short --branch` and `git diff --name-only`.
4. Remove or exclude temporary demo artifacts and generated output.
5. Sync `origin/main` before final verification.
6. Run relevant verification after the sync.
7. Stage only intentional files; do not use `git add .`.
8. Commit with conventional Chinese subject.
9. Push branch.
10. Create MR/PR into `main`.
11. Merge only the MR/PR for the current branch.
12. Clean up the feature worktree after a successful merge when repo instructions require it.

## Deployment Gate

Deploy only after the MR/PR is confirmed merged.

Before `make deploy`:

1. Switch to the main worktree or another clean deployment worktree.
2. Sync the deployed branch:
   ```bash
   git checkout main
   git pull --ff-only origin main
   ```
3. Confirm there are no unexpected local modifications:
   ```bash
   git status --short --branch
   ```
4. Run `make deploy` from the repo root:
   ```bash
   make deploy
   ```

## Reporting

Report:

- Commit hash
- MR/PR URL and final merged status
- Verification commands and results
- `make deploy` result
- Any worktree cleanup performed

## Failure Rules

- If verification fails, do not commit or create MR.
- If MR creation or merge fails, do not deploy.
- If `git pull --ff-only origin main` fails before deploy, stop and report.
- If deployment fails, report the failing command and relevant output; do not claim release success.
