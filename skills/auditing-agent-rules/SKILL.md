---
name: auditing-agent-rules
description: >-
  Audits the agent rules that load in every session (`~/.claude/rules/`, `CLAUDE.md`, and the Codex `AGENTS.md` built from them) and makes them smaller without losing behavior.
  Finds text written for older models, duplicates, and procedures that belong in a skill; shortens one item at a time; and runs the old and new text side by side in isolated Claude Code and Codex sessions before the change is delivered.
  Use when the operator says the rules have grown, asks to review, trim, merge, or retire rules, or asks whether a rule is still needed (ルールを見直して, ルールが肥大化している, ルールを短くして, このルールはまだ必要か, ルールの棚卸し, rule audit, compact the rules); after the default model changes; when a scheduled rule review runs; and before shortening or removing even a single rule, to check that behavior holds.
  Not for adding a new rule, for auditing skill bodies or an application's prompts, or for deploying rules to the clients.
metadata:
  tags: ["rules", "claude-code", "codex", "audit", "prompt"]
---

# auditing-agent-rules

Always-loaded rules cost context in every session, and they grow because each incident adds an exception and a reason.
Shortening them is easy to get wrong: a rewrite that reads as equivalent can still drop a behavior.
So audit first without changing anything, change one item at a time, and compare behavior before delivering.

## Flow

### 1. Scope

- List the rule files that load in every session, with bytes and lines for each.
- Find the source of truth of each file. A deployed copy is overwritten by the next deployment, so the edit goes to its source repository.
- Leave out files that another tool or team manages, and name them in the report.

### 2. Audit

Do not edit anything in this step.

- Read every file in scope in full.
- Scan for dated patterns with the `prompt-audit` subcommand of the `claude-api` skill when it is available. It covers text written for older models, contradictions, and instructions that the setup has outgrown.
- Use `git log -L <start>,<end>:<file>` on a candidate to learn when and why it was added.
- Put each candidate in one class:

| Class | Test | Action |
| --- | --- | --- |
| Stale | It names something that no longer exists, or a hook or the client now decides it. | Remove or correct |
| Too long | Several sentences or reasons state one behavior, or another rule repeats it. | Merge and shorten |
| Misplaced | It is a procedure for one kind of task. | Move to the skill for that task |
| Preference | Only the operator can say whether it is still wanted. | Ask |
| Keep | It guards approvals, credentials, destructive actions, or a block set on purpose. | Leave |

Check a "stale" claim against the current state: run the hook with sample input, read the tool's help, or search for the name.
That a newer model probably behaves better is a guess until a probe shows it.

Look at what a rule makes the agent print or do as well as at its own length.
A short rule that adds lines to every reply can cost more than a long one.

### 3. Report and choose one item

Report the sizes, the candidates with file, lines, class, evidence, and expected saving, and what the audit did not cover.
Recommend one item to start with: stale text first, then the largest saving.
Ask for approval to rewrite and compare it, with the number of runs and the estimated cost.

When a scheduled task started the audit, stop after the report. The rewrite spends money and changes how every later session behaves, so it waits for the operator.

### 4. Rewrite

Work on a feature branch of the source repository.

- Before writing, list each behavior that the old text requires. The new text keeps every one, or the report names the ones it drops.
- Write the decision the agent has to make, and replace a list of past incidents with one reason that covers them.
- Keep section headings, because other rules and skills refer to them.
- Search the repositories that hold rules, skills, hooks, and docs for text that depends on the old wording. Include hidden directories in the search, because rule sources often sit in one.

### 5. Compare

Follow `references/comparing-rules.md`. It covers scenarios, the runner `scripts/compare_rules.py`, and how to read the results.

### 6. Act on the result

| Result | Next step |
| --- | --- |
| Same behavior | Continue to the report. |
| The new text loses a behavior | State that behavior more directly, then rerun the scenario and one variant of it. |
| Both texts fail, or runs stop for an unrelated reason | The scenario is at fault. Fix it and rerun both texts. |
| Results vary between runs of the same text | Add runs before drawing a conclusion. |

After changing the text, rerun every scenario that the changed sentence can affect, and report which scenarios ran only on the earlier text.

### 7. Show and deliver

Show the operator:

- the new text in full, with the saving for the item and for the whole file
- a table of scenario, client, runs, and result for the old and new text
- regressions found on the way, scenarios that were rebuilt, and the actual cost
- behaviors dropped on purpose, and what the comparison did not cover

If the old text passed as well, say that the result shows no regression, not an improvement.

Deliver one item per PR or MR through the repository's normal review, after the operator approves.
The change takes effect only after the rules are deployed to the clients, and only in sessions started after that.
Then return to step 3 for the next item.
