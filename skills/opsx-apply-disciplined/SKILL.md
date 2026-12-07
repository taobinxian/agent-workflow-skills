---
name: opsx-apply-disciplined
description: "Disciplined implementation of OpenSpec changes with enforced TDD and verification. Use this instead of bare /opsx:apply when implementing OpenSpec change tasks. Orchestrates OpenSpec apply + Superpowers TDD + verification into a mandatory pipeline."
---

# Disciplined OpenSpec Apply

Implements OpenSpec change tasks with **mandatory** Superpowers discipline checkpoints.

<HARD-GATE>
You MUST follow this exact pipeline for every task. No shortcuts. No "just this once."
Skipping any step means stopping and restarting from the skipped step.
</HARD-GATE>

## Pipeline Per Task

For each pending task in the OpenSpec change:

```
┌─────────────────────────────────────────────┐
│  1. CLASSIFY — Is TDD required?             │
│     → Pure delete/config/type/rename? NO    │
│     → Logic change (incl. frontend)? YES    │
├─────────────────────────────────────────────┤
│  2. RED — Write failing test first          │
│     Invoke: superpowers:test-driven-dev     │
│     Run test → confirm FAIL                 │
├─────────────────────────────────────────────┤
│  3. GREEN — Minimal implementation          │
│     Write just enough code to pass          │
│     Run test → confirm PASS                 │
├─────────────────────────────────────────────┤
│  4. REFACTOR — Clean up                     │
│     Improve code quality                    │
│     Run test → confirm still PASS           │
├─────────────────────────────────────────────┤
│  5. MARK — Update tasks.md checkbox         │
│     - [ ] → - [x]                           │
└─────────────────────────────────────────────┘
```

## Pipeline Per Task Group

After completing each numbered group (e.g., all of "## 2. Shared Utils"):

```
┌─────────────────────────────────────────────┐
│  VERIFY — Run full test suite               │
│  Invoke: superpowers:verification-before-   │
│          completion                          │
│  Run: pytest / npm run build / etc.         │
│  Paste full output. Count failures.         │
│  Only claim "group complete" with evidence. │
└─────────────────────────────────────────────┘
```

## Pipeline On Final Completion

After all tasks are done:

```
┌─────────────────────────────────────────────┐
│  REVIEW — ALL changes, no exceptions        │
│  Invoke: superpowers:requesting-code-review │
│  Fix all Critical + Important findings.     │
│  Re-run verification after fixes.           │
├─────────────────────────────────────────────┤
│  CHECKLIST — Before claiming "complete":    │
│  - [ ] 门禁1: TDD or exemption declared    │
│  - [ ] 门禁2: verification evidence shown   │
│  - [ ] 门禁3: code review done + fixed      │
│  All three checked = can claim complete.    │
├─────────────────────────────────────────────┤
│  ARCHIVE — Suggest /opsx:archive            │
└─────────────────────────────────────────────┘
```

## TDD Exception Classification

| Task Type | TDD Required? | Reason |
|-----------|---------------|--------|
| Delete dead code/files | NO | No new logic |
| Add enum/type/interface | NO | Type definitions, no runtime logic |
| Rename/move (no logic change) | NO | Mechanical refactor |
| Config/docs change | NO | No code behavior |
| Pure visual change (className/static JSX, no new behavior) | NO | Treated as rename/move |
| Frontend logic (Hook/util/component pure fn) | YES | Logic; wire frontend unit tests via the repository's frontend test command (e.g. `npm run test:frontend`) |
| Extract function to shared module | YES | Logic moves, must verify behavior preserved |
| Rewrite query (N+1, GROUP BY) | YES | Query logic changes |
| Add new utility function | YES | New logic |
| Change SSE format | YES | Wire protocol change |
| Buffer/batch implementation | YES | Complex new logic |

## How to Invoke

This skill replaces bare `/opsx:apply`. When user says "implement the change" or invokes `/opsx:apply`, use this disciplined pipeline instead.

## Steps

1. Run `openspec status --change "<name>" --json` to get current state
2. Run `openspec instructions apply --change "<name>" --json` to get task list
3. Read all context files (proposal, specs, design, tasks)
4. For each pending task → run the Pipeline Per Task above
5. After each group → run the Pipeline Per Task Group above
6. After all tasks → run the Pipeline On Final Completion above
