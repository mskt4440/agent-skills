# Monitoring a run

Read the implementer's session record to notice a stall or a loop early.
The record does not show whether the result is right, so it never replaces the review of the diff.
A process running as the same OS user on the same host can read the files directly; for a remote host, run the same commands there.

## Where to look

Checked with Claude Code 2.1.358 and Codex 0.180.0.
The format can change between versions, so when a field is missing, check the format before treating the run as abnormal.

| | Claude Code | Codex |
| --- | --- | --- |
| File | `~/.claude/projects/<dir>/<session-id>.jsonl` | `~/.codex/sessions/<yyyy>/<mm>/<dd>/rollout-*-<session-id>.jsonl` |
| Last activity | `timestamp` of the last line that has one; some trailing lines have none | `timestamp` of the last line |
| Failed tool call | a `tool_result` with `is_error: true` | an `item_completed` event whose `CommandExecution` item has `status: "failed"`, with `exit_code` |
| Tokens | `message.usage` | the `token_count` event |
| Finished | `claude -p` has exited and its result JSON exists | a `task_complete` event after the last `task_started`; a resumed session appends to the same file |

The records hold prompts and tool output, which can include sensitive text.
Extract only the fields you need and do not load the whole file:

```bash
# Claude Code
jq -c 'select(.timestamp) | {timestamp, type, tools: [.message.content? | arrays[] | {type, name, is_error}]}' <file> | tail -n 5
# Codex
jq -c '{timestamp, event: .payload.type, item: .payload.item?.type?, status: .payload.item?.status?, exit: .payload.item?.exit_code?}' <file> | tail -n 5
```

## How to read it

- Neither record grows while a command runs. When it has stopped growing, check whether the last entry is a tool call without a result before calling it a stall.
- Do not judge by the number of failures. A search without a match also exits with 1 and is recorded as a failure; look for the same failure repeating.
- Codex can take several seconds to exit after `task_complete`, so do not use the process to decide whether it has finished.
- `codex exec --ephemeral` leaves no record. Do not use it for a delegation, or save the `--json` output to a file.

## What to do

| State | Action |
| --- | --- |
| The record is growing, or a command is running | Wait. |
| The same failure repeats | Stop the run, and check the premises in the brief and the environment. |
| Finished | Read the report and the diff, and continue with Review in `SKILL.md`. |
| Independent work remains whose files do not overlap | Another implementer may be started, on its own sub branch and worktree. It is a new brief, so it needs an approval unless the earlier one covered it. |
