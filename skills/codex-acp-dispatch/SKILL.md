---
name: codex-acp-dispatch
description: >-
  Use this skill when the user asks to dispatch, delegate, or run tasks on
  OpenAI Codex via ACP / acpx (including code review, analysis, implementation,
  or multi-turn coding sessions) and ensure the dispatched threads appear in
  the local ChatGPT.app client without restarting.
---

# Codex ACP Task Dispatch (`acpx`)

Use the locally installed `acpx` CLI to dispatch tasks to Codex over the Agent
Client Protocol (ACP).

## Prerequisites & Local Setup

- `acpx` is installed globally (`/opt/homebrew/opt/node/bin/acpx`).
- Global acpx config lives at `~/.acpx/config.json` and launches
  `@agentclientprotocol/codex-acp` with `CODEX_PATH` pointing to the newer
  Codex binary inside `/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex`.
- Do **not** drop `CODEX_PATH`: the `codex` binary bundled inside `codex-acp`
  can lag behind ChatGPT.app and reject newer models configured in
  `~/.codex/config.toml` (such as `gpt-6.2-sol`).

## Mandatory `--cwd` Alignment (For ChatGPT.app Visibility Without Restart)

`codex app-server` filters threads by exact `cwd` match against project roots
registered in ChatGPT.app. If `--cwd` is not a registered project root, the
thread is still written to `~/.codex/state_5.sqlite` but will not show up under
an existing project in ChatGPT.app.

1. Before dispatching, pick the exact registered project root for the target
   project and pass it with `--cwd <dir>`.
2. If unsure which roots are registered in ChatGPT.app, query them read-only:

```bash
python3 -c '
import os, sqlite3
p = os.path.expanduser("~/.codex/state_5.sqlite")
con = sqlite3.connect("file:" + p + "?mode=ro", uri=True)
for (path,) in con.execute("SELECT DISTINCT path FROM project_roots ORDER BY path"):
    print(path)
'
```

3. Remind the user that live streaming output is watched on the `acpx` side;
   once the turn lands on disk, switching projects / refreshing in ChatGPT.app
   shows the thread without restarting the app.

## Permission & Output Flags

Choose permissions strictly according to task risk:

- **Read-only analysis / code review (default)**:
  `--approve-reads --non-interactive-permissions deny`
- **File edits / running commands (only when the user explicitly asks Codex to modify code or run actions)**:
  `--approve-all`

Output & timeout conventions:

- Use `--timeout 180` (or higher for large tasks) because trusted projects in
  `~/.codex/config.toml` may initialize local MCP servers on startup.
- Prefer `--format text` (default) or `--format quiet` for human-readable runs,
  and `--format json --json-strict` when parsing NDJSON events programmatically.
- If a `--json-strict` run exits empty or times out, re-run without
  `--json-strict` (use `--format text`) so stderr diagnostics are visible.
- When overriding the model explicitly with `--model`, pass only the base model
  ID without reasoning-effort brackets (for example `--model gpt-6-astra` or
  `--model gpt-6-luna`, not `gpt-6-luna[low]`). Usually omit `--model` so
  Codex uses the default model from `~/.codex/config.toml`.

## Standard Workflows

### 1. One-Shot Task (`codex exec`)

Use for standalone reviews, explanations, or single-pass changes:

```bash
acpx --cwd "<project_root>" \
  --approve-reads --non-interactive-permissions deny \
  --timeout 180 \
  codex exec "<clear task prompt with scope and done criteria>"
```

### 2. Multi-Turn Named Session (`-s <name>`) & Resuming Existing Threads

Use a named session whenever a task may have follow-up turns (especially
implementation → MR → APPROVED → merge & deploy, so everything stays in one
Codex thread in ChatGPT.app):

```bash
# Create session (prefer this over `codex exec` for implementation tasks)
acpx --cwd "<project_root>" codex sessions new --name "<task-name>"

# Or attach a named session to an existing Codex thread ID (from ~/.codex/state_5.sqlite)
acpx --cwd "<project_root>" codex sessions new --name "<task-name>" --resume-session "<codex-thread-id>"

# Send turns (reuses the same Codex thread via ACP session/resume)
acpx --cwd "<project_root>" \
  --approve-all \
  --timeout 1800 \
  codex -s "<task-name>" "<turn prompt>"

# Close session when completely finished
acpx --cwd "<project_root>" codex sessions close "<task-name>"
```

## Prompt Hygiene & Default Delivery Lifecycle

### Read-Only vs. Implementation Tasks

- State the exact goal, target files/directories, whether edits are allowed,
  and what output format to return.
- For quick or narrowly scoped queries, note that Codex does not need to scan
  unrelated skills or repositories.

### Full End-to-End Rule for Implementation Tasks (Mandatory Default)

Unless the user explicitly asks to keep changes local-only or stop before MR,
every **implementation / code-change** task dispatched to Codex MUST require the
complete delivery loop — **do NOT** add restrictions like `"不要 git push"` or
`"改动保留在工作区"` that block Codex's standard workflow:

1. **Isolated branch / worktree**: Work off the latest `origin/main` in a
   dedicated feature branch / worktree (never commit directly to `main`).
2. **Implement & verify**: Complete the implementation and run all relevant
   tests / typechecks / E2E checks until green.
3. **Commit, push & create MR**: Stage only intentional files (never sweep
   unrelated untracked files), commit with the repo's conventional format, push
   to `origin`, and create the MR/PR into `main` (e.g. via Codeup client).
4. **Track MR review until `APPROVED`**: Poll the MR review status against the
   **current HEAD SHA**. If review returns `CHANGES_REQUESTED` / `REJECTED`,
   fix the issues, re-verify, push the new revision, and continue polling until
   the current HEAD revision receives explicit `APPROVED` (and check
   `TO_BE_MERGED` + `NO_CONFLICT` + HEAD SHA match).
5. **Report before merge**: Report the MR URL, verification summary, and
   `APPROVED` status to the user (do not auto-merge unless explicitly asked).
6. **Timeout budget**: Because MR creation + AI/human review polling takes
   several minutes, pass a sufficient timeout (e.g. `--timeout 1800`) and run
   as a background task.

### Mandatory Caller-Side Acceptance (Design & UI Visual Fidelity)

1. **Independent design verification**: Do not rely solely on Codex's
   self-reported test summary or MR approval; independently verify the actual
   diff, migration/API contracts, and test evidence against the approved
   design/OpenSpec.
2. **Visual & interactive inspection for UI changes**: Whenever a Codex task
   modifies frontend pages, navigation, styles, or interactive components,
   start a local/container preview or capture headless browser screenshots across
   the affected routes and interactive states, and inspect them side-by-side
   against the visual design mockup/spec (layout, hierarchy, contrast,
   spacing, states, and navigation flows).
3. **Course-correct on any gap**: If implementation or visual/interactive
   behavior diverges from the design, send a focused corrective follow-up to
   the Codex session with concrete deviation details and re-verify before
   signing off.

## Verification & Troubleshooting

1. **Check config loading**:
   `acpx config show` should report `"loaded": { "global": true }` and show the
   `CODEX_PATH` entry under `agents.codex.argv`.
2. **Model error (`400 model_not_found` or `Model metadata ... not found`)**:
   - Check that the `CODEX_PATH` binary in `~/.acpx/config.json` still exists
     and is newer than the bundled `codex-acp` binary (ChatGPT.app updates may
     move internal paths).
   - Verify binary version with `"$CODEX_PATH" --version`, or temporarily pass
     a supported base model via `--model`.
3. **Thread not visible in ChatGPT.app**:
   - Confirm the dispatched thread's `cwd` matches one of the `project_roots`
     paths in `~/.codex/state_5.sqlite`.
