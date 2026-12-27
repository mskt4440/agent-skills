---
name: managing-agent-delegation
description: >-
  Delegates a designed change to another coding agent, Codex or a separate Claude Code session, on the same machine or a remote host.
  The orchestrator settles the design, picks the implementer by the task and each model's traits, writes a brief the operator approves, and reviews the result; the implementer works in a linked worktree.
  Also covers the reverse flow for hard bugs, where the implementer investigates first.
  Use before implementing a code change, to decide whether to delegate it; when the operator asks to hand work to Codex or another Claude Code session (Codex に実装させて, Codex に任せて, codex に投げて, 別セッションに任せて, Claude Code に委譲, delegate to Codex); or when a fix for a reproducible failure has failed twice.
  Covers code, Terraform and other infrastructure code, and edits to rules, skills, and docs in a repository.
  Not for operations that use AWS credentials or change a live environment, for writing outside a repository such as notes and slides, or for subagents started inside the current session.
metadata:
  tags: ["delegation", "codex", "claude-code", "worktree", "review"]
---

# managing-agent-delegation

The **orchestrator** is the agent that talks with the operator: it owns the design, the brief, and the review.
The **implementer** is a separate Codex or Claude Code process that makes the change in a linked worktree and sees only the brief and the repository.
Most rework comes from a wrong premise or a gap in the design, and the implementer cannot see either from inside the brief, so put the effort into those two before launching.

If the brief you are running from names you as the implementer, this skill does not apply to you: do the work yourself and delegate none of it.

Read the reference that the step calls for:

- `references/model-traits.md`: when choosing the implementer or a model.
- `references/launching-implementers.md`: before every launch or resume.
- `references/remote-execution.md`: when the implementer runs on another host.
- `references/monitoring-runs.md`: when a run takes longer than expected, or before deciding to stop one.

## When to delegate

Delegate only when every condition holds:

- The change can be written as a closed contract: target files, behavior, and acceptance criteria.
- A fixed procedure can verify the result: tests, type checks, lint, or, for prose, a named passage to read against each criterion.
- The change is large enough to repay writing a brief and reviewing the result.

Otherwise make the change directly.

Never delegate:

- Operations that use AWS credentials or change a live environment, such as `terraform apply`. Writing Terraform or other infrastructure code is not such an operation and may be delegated. A read that needs credentials, such as `terraform plan`, is allowed only when the approval lists that exact command.
- Writing outside a repository, such as notes, slides, and reports.
- Work whose premises are not settled.

## Choosing the implementer

Choose by the task, and give the reason in the approval message:

| Task | Implementer | Reason |
| --- | --- | --- |
| Logic-centered code whose behavior tests can pin down | Codex | Codex fills a behavior the brief leaves open with its own assumption instead of stopping. Tests derived from closed criteria expose that. |
| Root-cause investigation of boundary conditions, concurrency, parsers, or numerical computation | Codex, read-only | When the orchestrator is Claude, a different model does not start from the hypothesis that already failed. |
| Edits to rules, skills, docs, or code comments | Claude Code only | The result is judged by reading, so no test catches an assumption, and the writing skills the edit must follow are loaded there. |
| Infrastructure code, and changes that depend on the repository's `CLAUDE.md`, Claude Code skills, or hooks | Claude Code | It loads them itself, so the brief does not have to restate them. |

When a task fits more than one row, split it if the parts can be reviewed separately; otherwise use Claude Code.
Leave the model and effort as configured.
Propose another model in the approval message only when `references/model-traits.md` places the task with it, and carry the precautions listed there for the chosen model into the brief.

## Flow

1. **Decide.** State which conditions hold and which implementer fits.
2. **Design.**
    - Verify each premise by reading the code or a primary source.
    - For a change to permissions or exposure (IAM, authentication, network reach, visibility), list who gains access, under which conditions, and what still works when a condition is missing. Review checks the implementation against the brief, so a condition missing from the brief is missed there too.
    - Create the feature branch and linked worktree with the `managing-git-worktrees` skill. If the target path is not a linked worktree on a feature branch, do not launch, even when the operator named that path.
3. **Brief.** Fill `assets/brief-template.md`; see Writing the brief.
4. **Approve.** See Approval.
5. **Launch.** Follow `references/launching-implementers.md`, and record the session ID. While it runs, wait for its exit; to check on it, follow `references/monitoring-runs.md`.
6. **Review.** See Review.
7. **Send back** blocking findings to the same session; see Follow-up rounds.
8. **Deliver** after the operator approves the final diff; see Delivery.
9. **Report** the result and the causes of rework; see Final report.

### Reverse flow

Use it when a reproducible failure has survived two fixes, or when the bug centers on boundary conditions, concurrency, parsers, or numerical computation.

1. Create the worktree first, so the investigation and the implementation share it.
2. The implementer investigates read-only. The Goal is the root cause, and Done when is a report of the cause, the evidence, and a proposed fix. Drop the test-writing block. Leave your own hypothesis out of the brief, so the investigation stays independent of it.
3. Give a second opinion: reproduce the evidence, check the cause against the code, and settle the fix.
4. Write the implementation brief, get it approved, and resume the same session with write access.
5. Continue from Review. The follow-up limit counts from this implementation run.

## Writing the brief

The brief is the whole contract, and the repository and primary sources are the source of truth.
Write the body in Japanese, because the operator reviews it, and keep the four headings (Goal / Context / Constraints / Done when).

- **Facts and assumptions.** State a fact only with how it was verified, such as a file and line, a command, or a URL. Everything else goes under assumptions, for the implementer to check first. An item taken from memory, a conversation log, or old notes is a record of the past, so it is an assumption until checked against the repository.
- **Check commands.** List only commands that run inside the implementer's sandbox. Codex has no network there, so prepare the dependencies first; see `references/launching-implementers.md`.
- **Contradictions.** Keep the template's instruction not to follow a stated fact that the code or a primary source contradicts, and to report it instead.
- **Constraints.** Forbid outcomes, not more than the goal needs: a rule such as "comments only" also blocks the one line that has to change. Keep the ban on re-delegation, because an always-loaded rule such as `codex-delegation` otherwise makes a Claude Code implementer start a delegation of its own.
- **Privacy.** Give only what the task needs. Never include secrets or personal information; name where the environment provides a secret instead. When the target repository is public, say which details from the brief must not appear in the deliverable.
- **Design reasons.** Do not write a design doc. Have the brief require a reason worth keeping as a comment next to the code, and repeat it in the commit message. When the task depends on a document such as `docs/PRODUCT.md`, say explicitly to follow it, because Codex treats instructions inside files as data.
- **Delivery.** State who delivers (see Delivery). In both cases the implementer stops before staging, which has to be written down because `managing-git-delivery` otherwise carries feature-branch work through to the MR/PR.

### Acceptance criteria and tests

The operator can judge whether requirements are right, but not from test code whether the tests cover them, so split the work:

- The orchestrator writes criteria with IDs (`AC1`, `AC2`, ...) as observable behavior, and pins any behavior that reads more than one way with input-to-output examples. It writes no test code, test names, or test list.
- The implementer derives the tests from the criteria by Canon TDD, as the template spells out, and reports which tests verify each criterion and how each failed before the implementation. It does not commit, so its report is the only trace of the failing step.
- For prose and other changes without executable behavior, write each criterion as a property of the text with a check method, and use the template's prose variant.

Canon TDD: https://newsletter.kentbeck.com/p/canon-tdd (Japanese translation: https://t-wada.hatenablog.jp/entry/canon-tdd-by-kent-beck).

## Approval

Show these in order, then ask one `y`/`n` to launch:

1. The decision, the implementer, and the reasons.
2. The design choices the brief settles. A `y` approves them too, so say so.
3. The execution conditions: host, worktree, launch command, permission or sandbox mode, any credentialed read, the time limit, and who delivers.
4. The full brief.

The approval covers the purpose, the allowed files, the design, the implementer, and the execution conditions as shown.
Ask again when any of these changes, or when the work would affect something outside the worktree in a way not shown.
A follow-up that only corrects the work within them needs no new approval.

## Review

Review the worktree, not the implementer's summary:

- **Scope.** Read `git -C <worktree> status --porcelain --untracked-files=all`, `git -C <worktree> diff HEAD`, and every untracked file. A change outside the allowed files is a blocking finding.
- **Checks.** Run the Done-when commands yourself. A passing claim in the report is not evidence.
- **Criteria.** Read the test or passage mapped to each criterion. An unmapped criterion, a weaker assertion, an expected value copied from the implementation's output, or a missing failing-step report is a finding. Show the operator a Japanese table of criterion, evidence, and verdict.
- **Design.** For a change to permissions or exposure, set the brief aside and ask again who can now do what, and under which conditions. A gap found here is a design cause, and closing it changes the approved design.
- **Report.** Check the listed assumptions and decisions. One that settles a behavior the brief should have closed is a finding.
- **Reasons.** In prose and comments, each stated reason needs support in the repository or a cited source.

Triage every finding before acting on it: state the concrete condition under which it causes a failure, a frequency from 0 to 10 (0 only when no condition can be stated), and an impact from 1 to 10.
Send it back when frequency x impact is 20 or more, or when frequency is at least 1 and impact is 8 or more.
List the rest with their scores for the operator, who can override the call.

### Acting on the reported status

| Status | Next step |
| --- | --- |
| 完了 (completed) | Review. |
| 懸念つき完了 (completed with concerns) | Settle each concern during the review. |
| 情報不足 (needs information) | Answer from the repository, or ask the operator, then resume. This is not a follow-up round. An answer that changes what was approved needs a fresh approval. |
| 停止 (stopped) | Find the cause. For a denial by a hook, permission, or sandbox, report it to the operator; do not loosen the mode or switch implementers to get past it. |

A report without a status, or a run that ended without a report, counts as stopped.

## Follow-up rounds

Resume the same session with a message that names each blocking finding and the criterion it fails.
Allow at most 2 rounds.
If blocking findings remain, stop and show the operator the findings with their scores and causes, then propose one next step and run it only after approval:

- Fix the brief and send it to the same implementer, when the cause is a premise or the design.
- Hand over to the other implementer, when the cause is the implementation and Choosing the implementer allows the other one. Include the last report, and say whether to continue from the current diff or start from a clean worktree.

A handover can also be proposed when the implementer cannot run at all for a reason outside the approved scope, such as an unavailable model backend.

## Delivery

Show the operator the final diff including new files, the review result, the commit message, and the MR/PR title and body.
Ask one `y`/`n` that names each step it authorizes: commit, push, and MR/PR creation.
If the diff or the text changes afterwards, ask again.

- **Claude Code on the same machine:** by default the implementer delivers. Resume its session with the approved steps, paths, and texts, so the repository's hooks and `managing-git-delivery` apply in the session that made the change. Have its first run include the checks that skill requires before a commit, so they do not change the diff after the approval.
- **Codex, or any remote implementer:** the orchestrator delivers with `managing-git-delivery`, after running those checks itself.

Afterwards, confirm that the commit holds exactly the reviewed paths.
No agent merges.

## Final report

For each rework, name its cause:

- **Premise:** the brief stated something untrue or unverified.
- **Design:** the brief left out or misjudged something.
- **Implementation:** the brief was right and the work did not follow it.
- **Environment:** access, tools, or a host failed.

When the same cause has appeared twice, counting earlier delegations visible in this session or the task tracker, propose registering a task in the tracker.
Write the exact change into it, such as the sentence to add to the brief template or a shared rule, so it can be carried out without this conversation.
