---
description: Auto-trigger for deciding whether another agent implements a code change
---

# Codex Delegation Auto-trigger

This rule applies to Claude Code only.
Codex reads it because `apm compile -g` cannot leave it out; in Codex, ignore it and implement the change directly.

Before implementing a code change, invoke the `managing-agent-delegation` skill to decide whether to delegate the implementation, and to which agent.
Also invoke it when the operator asks to delegate to Codex or another Claude Code session, or when Claude's fix for a reproducible failure has failed twice.
