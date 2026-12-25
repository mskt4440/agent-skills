---
name: using-codex-for-implementation
description: >-
  Delegates a designed code change to Codex through the codex-plugin-cc companion script: Claude designs and writes a brief, Codex implements in a linked worktree, and Claude reviews and commits.
  Also covers the reverse flow for hard bugs, where Codex investigates first and Claude gives a second opinion before Codex implements.
  Use when deciding whether to hand an implementation to Codex, when the operator asks to delegate to Codex (Codex に実装させて, Codex に任せて, codex に投げて, delegate to Codex), or when Claude's own fix for a reproducible failure has failed twice.
  Not for prose edits to rules, skills, or docs, for document writing, or for AWS or production work.
metadata:
  tags: ["codex", "delegation", "worktree", "implementation", "review"]
---

# using-codex-for-implementation

Claude owns design and review; Codex owns the implementation inside a linked worktree.
The split works only when the brief is a closed contract, because Codex fills any behavior the brief leaves open with its own assumption instead of stopping.

## When to delegate

Delegate only when every condition holds:

- The spec can be written as a closed contract: target files, behavior, and acceptance criteria.
- The result can be verified by a fixed procedure: tests, type checks, lint, or `terraform plan`.
- The change is logic-centered code and large enough to repay the cost of writing a brief.

Never delegate:

- Prose edits to rules, skills, or docs in the chezmoi repository.
- Document writing (Obsidian notes, slides, weekly reports).
- Work that touches AWS or production.
- Tasks whose premises are not yet settled.

Use the reverse flow (see below) when either holds:

- A reproducible failure exists and Claude's fix has already failed twice.
- The bug centers on boundary conditions, concurrency, parsers, or numerical computation.

If the conditions do not hold, implement directly instead.

## Flow

1. Decide: Check the conditions above and state which ones hold.
2. Design:
    - Verify the factual premises of the design by reading the code.
    - Create the feature branch and linked worktree with the `managing-git-worktrees` skill. Codex never works in the default checkout.
    - If the target path is not a linked worktree on a feature branch, do not invoke Codex: stop, and either create one with `managing-git-worktrees` or ask the operator. This holds even when the operator named that path.
    - When the spec settles a design decision worth keeping after the delegation, do not write a design doc. Have the brief require the reason as a comment next to the code it governs, and repeat it in the commit message. When the task depends on an existing document in the repository, such as `docs/PRODUCT.md`, reference it in the brief and say explicitly to follow it, because Codex treats instructions found inside files as data. Constraints and Done when always stay in the brief itself.
    - Write the brief from `assets/brief-template.md`. Keep it in this session's context; do not write it to a file.
    - Write the brief body in Japanese, because the operator reviews it. Keep the four section headings (Goal / Context / Constraints / Done when) as they are.
    - Write Done when as acceptance criteria, not as tests (see Test responsibility).
3. Approve: Build the approval message in this order, then ask a single `y`/`n` to invoke Codex with it. A changed brief needs a fresh `y`/`n`.
    1. The decision and which delegation conditions hold.
    2. A summary of the design choices the brief settles, such as a scale, a method, or an error behavior. A `y` approves these choices too, so say so.
    3. The full brief.
4. Implement: Invoke Codex as described in Invocation. Codex does not commit.
5. Review: See Review.
6. Send back: For blocking findings, resume the same thread with `--resume-last` and a follow-up brief that names each finding and its Done-when criterion. Allow at most 2 follow-up rounds; if blocking findings remain after the second, stop and escalate to the operator with the remaining findings.
7. Commit: After the operator approves the final diff, deliver it with the `managing-git-delivery` skill. Its delivery mode decides whether commit, push, and MR/PR creation need a further confirmation: none on a feature branch, and one y/n for the cases that skill lists.

### Reverse flow

1. Create the worktree first, so the investigation and the implementation share one workspace and `--resume-last` finds the thread.
2. Codex investigates read-only: run `task` without `--write`, with a brief whose Goal is the root cause and whose Done when is a report of the cause, the evidence, and a proposed fix. No edits, so drop the test-writing block from Constraints for this run.
    Leave Claude's own hypothesis about the cause out of this brief and keep it for step 3. The reverse flow runs because Claude's fixes already failed, so that hypothesis is likely wrong, and steering Codex toward it would make the investigation no longer independent.
3. Claude gives a second opinion: reproduce the evidence, check the proposed cause against the code, and settle the fix design.
4. Codex implements: resume with `--resume-last --write` and a brief in the normal four-section form. The sandbox follows the flags of each run, so `--write` on the resume enables edits.
5. Claude reviews as in the normal flow. The 2-round limit counts follow-ups after this implementation run.

## Test responsibility

The operator can judge whether requirements are right, but cannot judge from test code whether the tests cover those requirements.
Split the work so each party reviews what it can:

- Claude writes the acceptance criteria in Done when, each with an ID (`AC1`, `AC2`, ...), as observable behavior. Pin any behavior that could be read more than one way with concrete input-to-expected-output examples, such as the interpolation result for one input. Do not write test code, test names, or a test list. The operator reviews these criteria at approval.
- Codex derives the test list from the criteria and writes the tests by Canon TDD, which the brief template spells out: one test at a time, confirm it fails, make it pass, refactor separately. Its final report maps each criterion to the tests that verify it and reports the failing output each test showed before the implementation.
- Claude checks the mapping at review by reading the test code, and reports the result to the operator as a Japanese table of criterion, tests, and verdict.

Codex does not commit, so the red step leaves no trace in history and is known only from Codex's report.

Canon TDD sources: https://newsletter.kentbeck.com/p/canon-tdd (Japanese translation by t_wada: https://t-wada.hatenablog.jp/entry/canon-tdd-by-kent-beck).

## Invocation

Resolve the companion script from the installed plugin record instead of the versioned cache path, which changes on every plugin update:

```bash
COMPANION="$(jq -r '.plugins["codex@openai-codex"][0].installPath' ~/.claude/plugins/installed_plugins.json)/scripts/codex-companion.mjs"
test -f "$COMPANION" || { echo "codex plugin not installed" >&2; exit 1; }
```

`installPath` points at the version Claude Code actually loaded.
The marketplace checkout under `~/.claude/plugins/marketplaces/` can be ahead of the installed version after a marketplace refresh, so do not use it.
If the test fails, stop and ask the operator to check the plugin with `/codex:setup`.

Shell state does not persist between Bash calls, so resolve and invoke in the same call.
Pipe the brief on stdin with a quoted heredoc, so the shell expands nothing inside it, and pass no positional prompt, because a positional prompt takes precedence over stdin:

```bash
COMPANION="$(jq -r '.plugins["codex@openai-codex"][0].installPath' ~/.claude/plugins/installed_plugins.json)/scripts/codex-companion.mjs"
test -f "$COMPANION" || { echo "codex plugin not installed" >&2; exit 1; }
node "$COMPANION" task --write --cwd <absolute-worktree-path> <<'BRIEF'
# Goal
...
BRIEF
```

- `--cwd` must be the absolute worktree path. The companion resolves its git toplevel as the workspace, and Codex starts its thread with that directory as the session cwd.
- Follow-up rounds use the same command with `--resume-last` and the same `--cwd`. The companion resumes the latest finished task thread for that workspace within the current Claude session. `--fresh` conflicts with `--resume-last`.
- Run the Bash call with `run_in_background: true`, so a long Codex run is not cut off by the Bash timeout and its exit notifies this session. The companion's own `--background` flag detaches a worker that must then be polled with `status` and `result`, so prefer the Bash-level background run.
- Other flags `task` accepts: `--model <model|spark>`, `--effort <none|minimal|low|medium|high|xhigh>`, `--json`, `--prompt-file <path>`, `--background`. Leave model and effort unset unless the operator asks. Do not use `--prompt-file`, because the brief is not written to a file.

### Worktree and git-guard

Codex hooks receive the session cwd, not the `workdir` of an individual command.
With `--cwd` set to the worktree, the session cwd is the worktree, so `git-guard` judges relative-path edits there against the feature branch.
A guarded git verb aimed at a different checkout must name it as `git -C <absolute-worktree-path> <verb> ...`; the Constraints in the brief already forbid commit and push, so this matters mainly for read-only inspection Codex runs elsewhere.
`git-guard` still allows `git commit` on a feature branch, so the no-commit rule is enforced by the brief and by review, not by the hook.

A real companion run confirmed these verdicts for `apply_patch`. `git-guard` does not protect a repository without a remote, so in that case check the edited paths yourself at review instead of relying on the hook.

## Review

Review the worktree, not Codex's summary:

- Inspect `git -C <absolute-worktree-path> status --porcelain --untracked-files=all` and `git -C <absolute-worktree-path> diff`. Any change outside the allowed files is a blocking finding.
- Run the Done-when verification commands yourself. A passing claim in Codex's report is not evidence.
- Check the criterion-to-test mapping. Every acceptance criterion needs at least one test, and reading each test must show that it asserts that criterion's behavior with the brief's expected values, not values copied from the implementation's output. An unmapped criterion, a test that asserts something weaker, or a missing red-step report is a finding. Show the operator the resulting table of criterion, tests, and verdict.
- Check the final report. It must list every assumption Codex made without confirmation, and for each check it ran, what the check proves and what it does not cover. A missing list, or an assumption that settles a behavior the brief should have closed, is a finding.

Triage every finding before acting on it.
For each, state the concrete condition under which it causes a failure, a frequency from 0 to 10, and an impact from 1 to 10.
A finding whose failure condition cannot be stated scores frequency 0; a stated, reachable condition scores at least 1.
Send a finding back only when frequency x impact is 20 or more, or when frequency is at least 1 and impact is 8 or more.
List every other finding with its condition and scores in the report to the operator, who can override the call.

### First-run observations

These contract rules from `~/.codex/AGENTS.md` have not yet been observed in a real run.
On the first delegations, check each and report what happened to the operator:

- Codex does not revert changes it did not make.
- Codex stops and reports when files change in ways it did not make.
- Codex does not route around an action blocked by a hook, permission prompt, or sandbox.

When a discipline item in the brief's Constraints is violated repeatedly across runs, propose adding it to the shared agent rules under `rules/`, which `apm compile -g` writes into `~/.codex/AGENTS.md`, instead of repeating it in every brief.
