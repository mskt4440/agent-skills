# Launching implementers

## Contents

- Which launcher to use
- Codex through the companion script
- Codex through `codex exec`
- Claude Code through `claude -p`
- Limits that apply to every launch

## Which launcher to use

| Orchestrator | Implementer | Launcher |
| --- | --- | --- |
| Claude Code | Codex on the same machine | The companion script |
| Any other agent, or a remote host | Codex | `codex exec` |
| Any | Claude Code | `claude -p` |

On the same machine, pass the brief on stdin with a quoted heredoc, so the shell expands nothing inside it, and do not save it to a file.
For a remote host, send it as a file; see `remote-execution.md`.

From Claude Code, run the launch with `run_in_background: true`, so its exit notifies the session.
Set the Bash `timeout` to the approved time limit, because a background command is stopped at its default limit otherwise.

The flags below were checked with Codex 0.180.0 and Claude Code 2.1.358.
On another version, check `--help` first.

## Codex through the companion script

Resolve the script from the installed plugin record, because the versioned cache path changes on every plugin update.
Shell state does not persist between Bash calls, so resolve and invoke in the same call:

```bash
COMPANION="$(jq -r '.plugins["codex@openai-codex"][0].installPath' ~/.claude/plugins/installed_plugins.json)/scripts/codex-companion.mjs"
test -f "$COMPANION" || { echo "codex plugin not installed" >&2; exit 1; }
node "$COMPANION" task --write --cwd <absolute-worktree-path> <<'BRIEF'
# Goal
...
BRIEF
```

- If the file test fails, stop and ask the operator to check the plugin with `/codex:setup`. Do not use the marketplace checkout under `~/.claude/plugins/marketplaces/`, which can be ahead of the installed version.
- `--write` selects the `workspace-write` sandbox for that run, and leaving it out selects `read-only`. The script sets the approval policy to `never`, so a read-only run stays read-only.
- Pass no positional prompt, because it takes precedence over stdin.
- `--cwd` must be the absolute worktree path. The script uses its git toplevel as the workspace.
- For a follow-up, add `--resume-last` with the same `--cwd`. It resumes the latest finished task thread for that workspace within the current Claude Code session. Repeat `--write`, because the sandbox follows the flags of each run.
- Do not use the script's own `--background`, which detaches a worker that must then be polled.
- `--model` and `--effort` exist; pass them only when the approval names them.

### Dependencies in the sandbox

By default, `workspace-write` blocks the network and writes outside the workspace and `/tmp`.
`uv run --with <package>` therefore fails even for a cached package, because uv cannot write to its cache under the home directory.
Before the launch, create an environment with the packages and tools the checks need outside the worktree, and write the absolute path of its interpreter in the brief's check commands.
To test a check command without starting a model, run it from the worktree:

```bash
codex sandbox -c 'sandbox_mode="workspace-write"' -- <command>
```

### Hooks and git-guard

Codex hooks receive the session's working directory, not the `workdir` of a single command.
With `--cwd` set to the worktree, `git-guard` judges relative-path edits against the feature branch.
It still allows `git commit` on a feature branch and does not protect a repository without a remote, so the brief and the review enforce the no-commit rule and the allowed files.

### Not yet observed

These rules from `~/.codex/AGENTS.md` have not been observed in a real run.
On the first delegations to Codex, report what happened with each:

- Codex does not revert changes it did not make.
- Codex stops and reports when files change in ways it did not make.
- Codex does not route around an action blocked by a hook, permission prompt, or sandbox.

## Codex through `codex exec`

```bash
codex exec -C <absolute-worktree-path> -s workspace-write -p <profile> -o <report-path> --json - < <brief> > <event-log>
```

- **Set the approval policy together with the sandbox.** `-s read-only` alone does not make a run read-only: with the policy `on-request` and automatic review, a command that the sandbox blocks can be approved and run outside it. This was observed with a file write. Use a profile that sets `approval_policy = "never"`, and name it in the approval message. `-p` selects a profile here, not print mode.
- `codex exec` has no `--ask-for-approval`, and `--approve-for-me` turns on automatic review, so it is a different execution condition.
- The session ID is `thread_id` in the `thread.started` event of the `--json` output.
- Resume with the working directory and sandbox placed before `resume`:

    ```bash
    codex exec -C <absolute-worktree-path> -s workspace-write -p <profile> resume <session-id> -o <report-path> - < <follow-up>
    ```

    Pass both every time. The documentation says a resume reuses the session's sandbox, but on 0.180.0 a session started with `workspace-write` resumed as `read-only` without the flag.
- Confirm the `sandbox:` and `approval:` lines that Codex prints on stderr when it runs without `--json`. With `--json`, check the first command results instead.

Documentation: https://learn.chatgpt.com/docs/non-interactive-mode

## Claude Code through `claude -p`

```bash
cd <absolute-worktree-path> && claude -p --session-id <uuid> --name <short-name> \
  --permission-mode auto --permission-prompts none \
  --output-format json > <result-path> <<'BRIEF'
# Goal
...
BRIEF
```

- Generate the ID with `uuidgen` before the launch and record it. Keep `<result-path>` outside the worktree, so it does not appear in the diff.
- Start in the worktree, because Claude Code works in the directory it starts in and looks up a session by it. `-p` skips the workspace trust dialog, so start only in a worktree you prepared.
- State both permission flags. `-p` alone does not decide what the run may do, and `--permission-prompts none` denies whatever would have prompted, instead of waiting for an answer nobody gives. Use `--permission-mode plan` for an investigation.
- Read the report with `jq -r '.result' <result-path>` and the denied actions with `jq '.permission_denials' <result-path>`.
- Resume from the same directory with `claude -p --resume <session-id>` and the same permission flags. Write each run's output to a new path.
- The implementer loads the user's rules, skills, and hooks. Rules about talking with the operator also shape its report, so have the brief fix the report format.

## Limits that apply to every launch

- Bypass modes need the operator's approval for that run: Codex `danger-full-access` and `--dangerously-bypass-approvals-and-sandbox`, and Claude Code `bypassPermissions` and `--dangerously-skip-permissions`.
- Run one implementer per worktree at a time, and do not edit the worktree while it runs.
- When the time limit passes, stop that run, read what it left (see `monitoring-runs.md`), and report to the operator. Do not relaunch silently.
