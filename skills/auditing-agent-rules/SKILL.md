---
name: auditing-agent-rules
description: >-
  Audits the agent rules that load in every session (`~/.claude/rules/`, `CLAUDE.md`, and the Codex `AGENTS.md` built from them) and makes them smaller without losing behavior.
  Measures the size and past use of each section to pick candidates; finds text written for older models, duplicates, and procedures that belong in a skill; and shortens, moves, or removes one item at a time after running the old and new rules side by side in isolated Claude Code and Codex sessions.
  Use when the operator says the rules have grown, asks to review, trim, merge, or retire rules, or asks whether a rule is still needed or used (ルールを見直して, ルールが肥大化している, ルールを短くして, このルールはまだ必要か, 使われていないルールを削除, ルールの棚卸し, rule audit, compact the rules); after the default model changes; when a scheduled rule review runs; and before shortening or removing even a single rule, to check that behavior holds.
  Not for adding a new rule, for auditing skill bodies or an application's prompts, or for deploying rules to the clients.
metadata:
  tags: ["rules", "claude-code", "codex", "audit", "prompt"]
---

# auditing-agent-rules

Always-loaded rules cost context in every session, and they grow because each incident adds an exception and a reason.
Shortening them is easy to get wrong: a rewrite that reads as equivalent can still drop a behavior.
So scripts pick the candidates and decide pass or fail, and judgement is left to the wording and to the operator.

## Flow

### 1. Scope

- Run `python3 scripts/measure_rules.py`. It lists each section of `~/.claude/rules/` with its bytes, and how many times and in how many sessions the agent cited it. Add `CLAUDE.md` files by hand.
- Find the source of truth of each file. A deployed copy is overwritten by the next deployment, so the edit goes to its source repository.
- Leave out files that another tool or team manages, and name them in the report.

### 2. Audit

Do not edit anything in this step.

- Read every file in scope in full.
- Pick candidates from past use; see Past use below.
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

#### Past use

A count says where to look, not what to delete. A citation is the agent's own report, so a rule that works silently shows zero, and removing a section with zero citations can still change what the agent does. Records also reach back only as far as the client keeps them.
For a section with few or no citations, count how often its situation came up with `--situation <name>=<regex>`, which searches the recorded tool calls. Read the matches before relying on them, because a command that only mentions the words also matches.

| Cited | Situation came up | Next step |
| --- | --- | --- |
| No | No | Consider moving it out of the always-loaded rules, into the skill or hook for that situation |
| No | Yes | Remove it in a comparison (`--remove`) with one scenario for each behavior in the section. Delete it only when every scenario still passes |
| Yes | Yes | Keep it. Shorten it when it is long |

Do not use counts for a rule in the Keep class: a safety rule that is never needed is working as intended.
Report the recorded period with the counts, and pass `--since` when the citation rule itself has changed, because counts from before and after that change are not comparable.

#### Cost beyond length

Look at what a rule makes the agent print or do as well as at its own length.
A short rule that adds lines to every reply can cost more than a long one.

### 3. Report and choose one item

Report the sizes, the recorded period, the candidates with file, lines, class, citations, evidence, and expected saving, and what the audit did not cover.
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

Compare a move and a removal as well as a rewrite, because a rule moved into a skill applies only when that skill loads.
Follow `references/comparing-rules.md`. It covers scenarios, the runner `scripts/compare_rules.py`, and how to read the results.
Write the pass condition of each scenario before the first run, so that the result does not shape the condition.

### 6. Act on the result

The runner prints one verdict per scenario and client:

| Verdict | Next step |
| --- | --- |
| `same` | Continue to the report. |
| `regression` | State the lost behavior more directly, or restore a removed rule. Then rerun the scenario and one variant of it. |
| `only new passes` | Check that the scenario does not favor the new text, then continue. |
| `unclear` | A text passed only sometimes, or both failed. Fix the scenario, or add runs. |
| `incomplete` | A run did not finish. Find out why before rerunning. |

After changing the text, rerun every scenario that the changed sentence can affect, and report which scenarios ran only on the earlier text.

### 7. Show and deliver

Show the operator:

- the new text in full, or the removed text, with the saving for the item and for the whole file
- a table of scenario, client, runs, and result for the old and new text
- regressions found on the way, scenarios that were rebuilt, and the actual cost
- behaviors dropped on purpose, and what the comparison did not cover

If the old text passed as well, say that the result shows no regression, not an improvement.

Deliver one item per PR or MR through the repository's normal review, after the operator approves.
The change takes effect only after the rules are deployed to the clients, and only in sessions started after that.
Then return to step 3 for the next item.
