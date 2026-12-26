---
name: using-codex-for-implementation
description: >-
  Delegates a designed code change from an orchestrator (design, context, review) to an implementer agent.
  Claude-local form: Claude writes a brief, Codex implements in a linked worktree through the codex-plugin-cc companion script, and Claude reviews and commits.
  Personal-agent form: a personal agent hands a scoped brief to Claude Code or Codex, locally or on a remote host such as EC2, re-verifies the diff, and opens the PR.
  Also covers the reverse flow for hard bugs, where Codex investigates first and Claude gives a second opinion before Codex implements.
  Use when deciding whether to hand an implementation to Codex, when the operator asks to delegate to Codex (Codex に実装させて, Codex に任せて, codex に投げて, delegate to Codex), when Claude's own fix for a reproducible failure has failed twice, or when a personal agent delegates to Claude Code or Codex (人形から委譲).
  Not for prose edits to rules, skills, or docs in the Claude-local form, for document writing, or for AWS or production work.
metadata:
  tags: ["codex", "delegation", "worktree", "implementation", "review"]
---

# using-codex-for-implementation

The orchestrator owns design, context, and review; the implementer owns the implementation inside a linked worktree.
The split works only when the brief is a closed contract, because Codex fills any behavior the brief leaves open with its own assumption instead of stopping.

## Forms

| | Claude-local form | Personal-agent form |
| --- | --- | --- |
| Orchestrator | Claude Code in the operator's session | A personal agent that holds the operator's memory, conversation log, and goals |
| Implementer | Codex | Claude Code or Codex, chosen per task (see Choosing the implementer) |
| Where the implementer runs | The same machine, through the companion script | The same machine or a remote host such as EC2 |
| How the implementer is launched | The companion script | Each implementer's own non-interactive CLI (see Launching the implementer) |
| Who commits and opens the PR | Claude, with `managing-git-delivery` | The orchestrator, after the operator approves the final diff and the PR creation |
| Sections that apply | When to delegate through First-run observations | Personal-agent form, which reuses the Flow, Test responsibility, and Review with its own substitutions |

In both forms the operator approves the brief, and no agent merges.
Invocation, Worktree and git-guard, and the companion-script steps in Flow belong to the Claude-local form only.
Until the Personal-agent form section, "Claude" means the Claude-local orchestrator and "Codex" the Claude-local implementer.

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

## Personal-agent form

The personal agent is the orchestrator: it settles requirements with the operator, holds the context, writes and gets approval for the brief, reviews the result, and opens the PR.
The implementer, Claude Code or Codex, runs from the brief alone and never sees the orchestrator's memory directly.
Run the Flow above with these substitutions:

- Read "Claude" as the orchestrator and "Codex" as the chosen implementer.
- Replace Invocation and Worktree and git-guard with Launching the implementer, plus Remote execution when the implementer runs on another host.
- Replace what step 6 does after the second follow-up round with Follow-up limit and handoff.
- Replace step 7 with Review and delivery.

The brief keeps the template's four sections and its Japanese body, with the additions in Brief additions.
The Test responsibility split holds for code changes; a prose-only change uses the branch in Brief additions instead.

Decide with the first two conditions of When to delegate: the spec closes as a contract and a fixed procedure verifies it.
Work that touches AWS or production and tasks whose premises are not settled stay out in this form too; running the implementer on an EC2 host is where the work runs, not AWS work.
Prose edits to rules, skills, or docs may go to Claude Code in this form, because the orchestrator itself has no checkout to edit.

### Choosing the implementer

Pick by the nature of the task and state the reason in the approval message:

- Codex: logic-centered code verified by tests, and the reverse flow's investigation of boundary conditions, concurrency, parsers, or numerical computation.
- Claude Code: prose edits to rules, skills, or docs, and changes that depend on the target repository's Claude Code skills, hooks, or `CLAUDE.md`.

Prose edits to rules, skills, or docs are eligible for Claude Code only; never assign them to Codex.

### Follow-up limit and handoff

The 2-round limit of Flow step 6 holds unchanged. When blocking findings remain after the second follow-up round:

1. Stop the current attempt. Do not start a third round, a brief fix, or a handoff on your own.
2. Show the operator the remaining findings with their triage scores and, for each, its cause: a gap in the brief, or the implementer's work.
3. Then propose one next step, and run it only after a fresh approval:
    - A brief fix sent to the same implementer, when the cause is a gap in the brief.
    - A handoff to the other implementer, when each remaining finding traces to the implementer's work and the other implementer is eligible for the task.

A handoff is also proposable, through the same stop-report-propose order, when the implementer cannot run at all in the prepared environment for a reason the orchestrator cannot fix within the approved scope, such as a model backend that is unavailable.
Do not propose a handoff for a task that stopped on a hook, permission, or sandbox denial; report the denial to the operator instead.

Before proposing a handoff, re-judge the task against Choosing the implementer for the receiving implementer, because eligibility differs: a prose edit to rules, skills, or docs can go only to Claude Code.
When the receiving implementer is not eligible, do not hand over; escalate to the operator with the remaining findings.
The handoff brief includes the last checkpoint report (see Session continuity) and states whether the new implementer continues from the existing diff or from a clean worktree.

### Brief additions

- Role: state in Constraints that the receiver is the implementer for this task and not an orchestrator, and that it must not delegate the task or any part of it to another agent, including through an always-loaded rule that auto-triggers delegation, such as the shared `codex-delegation` rule. A Claude Code implementer otherwise loads that rule and may start a delegation to Codex of its own.
- Prose-only change: when the allowed files are rules, skills, or docs and the change has no executable behavior, drop the Canon TDD test-writing block from Constraints when writing the brief, not only at review. Write the acceptance criteria as observable properties of the text, give each a check method (a command such as `git diff --stat`, or a named section to read), and have Done when ask for a table of criterion, the section that satisfies it, and the check that confirms it, in place of the criterion-to-test mapping and the red-step report.

### Context pack

The orchestrator's memory, conversation log, and goals are the source of truth for context; the implementer gets only a scoped extract of them, written into the brief's Context section.

- Include only what the task needs: the background, the decisions already made, the documents to follow, and the related files.
- Restate each item as a fact for this task. Do not paste raw memory entries, log excerpts, or goal files.
- Never include secrets, credentials, tokens, or personal information about the operator or anyone else. If the task needs a secret at run time, name where the execution environment already provides it, not its value.
- A fact the orchestrator has not verified against the repository is written as an assumption, so the implementer checks it instead of building on it.

### Approval snapshot

The operator's approval covers only the brief and the scope as they stood when approved: the brief text, the allowed files, the implementer, the host and worktree, and the execution conditions in Launching the implementer.
Any change to one of these, including a follow-up brief or a handoff, needs a fresh approval before the implementer runs.
When the brief travels as a file, record its SHA-256 at approval; the file the implementer reads must have that hash.

### Launching the implementer

The companion script belongs to the Claude-local form only: it runs inside a Claude Code session and resumes threads within that session.
In the personal-agent form, on the same host or a remote one, launch each implementer through its own CLI's non-interactive mode, and show the exact launch command in the approval message.
The flags below were checked against `codex exec --help`, `codex --help`, and `claude --help`; check them again on the host that runs the implementer, because CLI versions differ.

- Codex: `codex exec -C <absolute-worktree-path> -s <sandbox> -` reads the brief from stdin, such as `< brief.md`.
    - Sandbox and approval policy are separate settings; state both.
    - `-s, --sandbox` takes `read-only`, `workspace-write`, or `danger-full-access`. Use `workspace-write` for implementation and `read-only` for an investigation run.
    - `codex exec --help` lists no `--ask-for-approval`; that flag (`-a never|on-request`) belongs to the interactive `codex`. For `codex exec`, the approval policy comes from the loaded configuration, so name the config profile (`-p <profile>`, which is a profile in Codex, not print mode) and the approval policy it sets in the approval message.
    - `--approve-for-me` routes approval requests through automatic review, so it is a different execution condition and needs explicit approval.
    - Resume with `codex exec resume <session-id>`, not `--resume-last`, which is a companion-script flag. Check `codex exec resume --help` for the flags it accepts, and restate the sandbox and profile on resume instead of assuming they carry over.
- Claude Code: `claude -p` (`--print`) makes the run non-interactive but does not decide what it may do; the permission settings do.
    - `--permission-mode` takes `acceptEdits`, `auto`, `bypassPermissions`, `manual`, `dontAsk`, or `plan`. Use `plan` for an investigation run.
    - `--permission-prompts none` denies anything that would prompt; the default `host` expects an SDK host to answer. State it, together with any `--allowedTools` or `--disallowedTools` list.
    - Start from the worktree directory, because Claude Code takes its working directory from where it starts. `-p` skips the workspace trust dialog, so launch only in the prepared worktree.
    - Fix the session ID with `--session-id <uuid>`, or read it from `--output-format json`, and resume with `claude -p --resume <session-id>` with the same permission flags.
- Bypass modes, such as Codex's `--dangerously-bypass-approvals-and-sandbox` or `danger-full-access` and Claude Code's `--dangerously-skip-permissions` or `bypassPermissions`, need the operator's approval for that run.

### Remote execution

When the implementer runs on another host, such as an EC2 instance, these points differ from the Claude-local Invocation:

- Brief transfer: the brief may be sent as a file, unlike the Claude-local form. After transfer, confirm on the remote host that the file exists and that its SHA-256 matches the approved hash; on a mismatch, do not launch.
- Execution conditions: launch as in Launching the implementer, and never rely on the host's CLI defaults or configuration without naming them.
- Authentication: two layers expire independently, the connection credentials that reach the host (for example, an SSH or SSM session) and the execution-side credentials the implementer uses there (for example, the model backend's credentials). Check both before launch. When a run fails on authentication, identify which layer expired before retrying, and do not obtain or substitute personal credentials.
- Pre-launch checks, all before the first run:
    - Working location: the path exists, is a linked worktree on the feature branch, and has a clean `git status`.
    - Sandbox writes: the chosen mode can write inside the worktree and the report path.
    - Network: whether the sandbox allows network access, and whether the task needs it, such as for dependency installs.
    - Verification tools: every Done-when verification command is installed and runs on the host.
- Logs and completion: fix a log path and a report path before launch, and have the launch wrapper write a completion marker holding the exit code after the implementer exits, so a crash still leaves a marker. Read the report only after the marker exists. A read-only run, such as the reverse flow's investigation under `-s read-only` or `--permission-mode plan`, cannot write the report path; there the implementer returns its report on stdout, and the wrapper saves it to the report path, for example with Codex's `-o, --output-last-message <file>` or by redirecting Claude Code's `--output-format json` output.
- Monitoring limits: set a poll interval and a maximum wall-clock time at launch, and state them in the approval message. When the limit passes without a marker, stop the run, collect the log, and escalate to the operator; do not relaunch silently.

### Review and delivery

The implementer does not stage, commit, or push.
The orchestrator reviews as in Review, with these additions:

- Collect the whole deliverable, not only `git diff`. `git diff` carries tracked changes only; a new untracked file's content does not move with it.
    - List the changed paths with `git -C <absolute-worktree-path> status --porcelain --untracked-files=all`.
    - Take tracked changes with `git -C <absolute-worktree-path> diff --binary HEAD`, and untracked files with `git -C <absolute-worktree-path> ls-files -z --others --exclude-standard` fed to an archive, such as `tar --null -T -`.
    - Record the SHA-256 of both artifacts, and check the hashes after each transfer.
- Re-run the Done-when verification commands in an environment other than the implementer's session, such as the orchestrator's own checkout at the same base commit with both artifacts applied. Confirm that the checkout's `git status --porcelain --untracked-files=all` lists the same paths as the implementer's worktree. A pass inside the implementer's session is not evidence.
- Check that the changed paths, untracked files included, stay within the allowed files, as in Review.
- Check the criterion-to-test mapping as in Test responsibility, or for a prose-only change, the criterion-to-section table from Brief additions.
- Review and publish the same set of changes: the commit holds exactly the paths reviewed and verified, untracked files included, and nothing else.

Then deliver in this order:

1. Show the operator the final diff, including the content of every new file, the review result, and the PR title and body. Ask a single `y`/`n` that approves the final diff and names the commit, push, and PR creation it authorizes.
2. If the diff or the PR text changes after that approval, ask again before any of those steps.
3. After the approval, the orchestrator commits, pushes, and opens the PR, with the operator as reviewer. The operator merges.

### Session continuity

Each run leaves enough for another session or the other implementer to continue:

- Record the implementer's session ID at launch, so a follow-up resumes that session instead of starting a fresh one. The resume command differs per implementer; see Launching the implementer.
- At the end of each run, and whenever the implementer stops early, it writes a checkpoint report to the report path, or returns it on stdout for the wrapper to save in a read-only run, with: status, what it did, what it decided, remaining work, assumptions made without confirmation, and what each check covers and does not cover.
- A resume, a new session, or a handoff starts from the latest checkpoint report and the worktree state, not from the orchestrator's memory of the run.
