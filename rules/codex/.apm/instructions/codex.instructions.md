---
description: Codex reading guide for the shared agent rules
---

# Codex Global Instructions

APM compiles this file from the shared agent rules in the `mskt4440/agent-skills` repository (`rules/common/` and `rules/codex/`), which are the single source of truth.
Edit those rule files, not this file.

Apply the shared rules in this file in Codex with these readings:

- References to Claude or Claude Code mean the current agent, and tool names map to the nearest Codex equivalent: the Bash tool is shell command execution, and Edit or Write is `apply_patch`.
  A rule that states it applies to Claude Code only is the exception: do not apply it in Codex.
- `AskUserQuestion` is not available; ask inline instead, one decision per message.
- Hooks named in the rules, such as `git-guard`, `package-management-guard`, `terraform-guard`, and auto-fmt, may not be registered for Codex; follow each rule without assuming a guard ran.
- `$CLAUDE_PROJECT_DIR` means the session's working directory.
- A skill named in the rules that is not installed for Codex is unavailable; say so instead of improvising its procedure.
