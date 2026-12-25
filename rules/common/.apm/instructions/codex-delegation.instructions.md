---
description: Auto-trigger for deciding whether Codex implements a code change
---

# Codex Delegation Auto-trigger

This rule applies to Claude Code only.
Codex reads it because `apm compile -g` cannot leave it out; in Codex, ignore it and implement the change directly.

Before implementing a code change, invoke the `using-codex-for-implementation` skill to decide whether to delegate the implementation to Codex.
Also invoke it when the operator asks to delegate to Codex, or when Claude's fix for a reproducible failure has failed twice.
