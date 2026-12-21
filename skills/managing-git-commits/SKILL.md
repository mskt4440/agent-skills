---
name: managing-git-commits
description: Git commit and push rules, including opening the MR/PR that a pushed feature branch needs. Use when the requested implementation work on a feature branch is complete and ready to deliver, and whenever the user asks for a commit, a push, or a delivery of changes to the remote (commit, コミット, push, プッシュ, git add, MR, PR). Not for edits that are still in progress.
---

# Git Commit and Push

This skill covers delivering finished work to the remote: commit, push, and the MR/PR a pushed feature branch needs.
On a feature branch, delivery runs without a confirmation prompt once the requested change is complete; the cases under Confirmation Required need one y/n first.

## Commit Messages

- Use conventional commits format
- Write in English

## Branch and Repository Policy

- Commit on the branch the work was prepared on. That is a feature branch unless `git-guard` leaves the repository's default branch unrestricted. Check the current branch before staging.
- `git-guard` alone defines when the default branch is unrestricted, and its per-repository exemption is the operator's authorization for direct default-branch commits. Where the default branch is unrestricted and the work was prepared on it, commit on it; do not create a feature branch just for the commit.
- The closest repository `AGENTS.md` (or equivalent project instructions) can tighten this — an extra review step, a narrower naming rule, a required worktree. It cannot authorize a direct commit to the default branch on its own: a repository claiming a trunk-based flow lifts the feature-branch requirement only where the `git-guard` exemption also applies.
- The managing-git-worktrees skill covers branch creation and naming.

## Delivery Modes

- **Feature branch: automatic.** When the work was prepared on a branch other than the default branch, and the requested change is complete and its checks pass, commit, push, and open the MR/PR without asking. `git-guard` denies commits and pushes that advance the default branch in repositories it does not exempt, so the MR/PR review is where the change is gated, and a feature-branch push and an open MR/PR can still be amended or closed before the merge. A failing check stops delivery: report the failure instead of committing around it.
- **Confirmation required.** The cases under Confirmation Required need one y/n before the first step they cover, even on a feature branch.
- An operator instruction not to commit or deliver yet, or to stop after a named step, overrides automatic delivery.

## Execution Model

The sequence runs in the working tree that holds the changes. When that is a linked worktree rather than the checkout the session started in, change into it as its own step first, and keep that move out of the commands below — a directory change carried in the same command as `git commit` or `git push` hides which working tree the commit landed in.

Until the push, the commit is local and amendable, so a `&&` chain — one invocation, not two — publishes it before the result can be looked at, and the correction from then on is a remote rewrite. Issue each step below as its own invocation and inspect its result before the next, whether delivery is automatic or confirmed: having no prompt removes the wait, not the review points.

1. `git add <specific paths>` — never `git add .`, `git add -A`, or a directory or wildcard path. A wildcard stages whatever else happens to be dirty in the tree, and the commit then carries changes nobody looked at.
2. `git diff --cached` — inspect ALL staged changes before committing, never limited to specific paths, since the commit will include everything in the index.
3. `git commit -m "..."` — in confirmation mode, use the message shown in the approval.
4. `git push -u origin <branch>` — name the remote and the branch every push. A bare `git push` resolves through configuration the command itself does not show, and on a branch with no upstream it has no target at all.
5. Open the MR/PR for a pushed feature branch right after the push. Create it from the tip just pushed and against the branch's base — the branch it was created from, or the target shown in the approval — naming that target explicitly, because a host default can pick a different base. If a host-specific MR/PR skill is installed for the remote's host, use it; any remote-sync check it runs still applies after the push, and when that check fails, stop and report instead of retrying. On GitHub without such a skill, follow `references/github-pr.md`.

If `git diff --cached` reveals unexpected files (stale stages from earlier work), unstage them with `git restore --staged <paths>` before committing. `--staged` rewrites only the index and leaves working-tree content alone, so it is not the destructive form of `git restore`.

In confirmation mode, a single approval covering multiple steps (e.g. "commit と push してよいですか?" → "y") is sufficient; the prompt enumerates the actions it covers. Do NOT re-confirm in conversation between approved steps.

## MR/PR Delivery

A feature branch exists to reach its target through review, so pushing it and opening its MR/PR are one delivery. This holds in every repository, including those where `git-guard` leaves the default branch unrestricted: the exemption permits direct default-branch work, but a feature branch pushed there still reaches the default branch through review. Only a push of the default branch itself, or of a branch that already has an open MR/PR, needs no new one.

The one other exception is a branch that the closest repository `CLAUDE.md` or `AGENTS.md` (or equivalent project instructions) says does not go through an MR/PR, such as a per-deck branch that is pushed only as a backup. Push such a branch without opening an MR/PR. The exception removes only the MR/PR step. How the branch later reaches the default branch, such as a local merge, needs its own instruction, and `git-guard` alone decides whether the default branch accepts it; the repository instruction does not authorize that merge.

- Before drafting the title and description, load the host-specific MR/PR skill for the remote's host — or `references/github-pr.md` on GitHub without one — and write them in the format it defines.
- In automatic mode, this delivery is the confirmation a host-specific MR/PR skill asks for before creating, so do not ask again. In confirmation mode, the approval prompt shows the exact title, description, and target branch, and its `y` serves that role; text changed after the approval needs a fresh y/n.
- Delivery covers commit, push, and MR/PR creation, and nothing after them: merging, approving, marking the MR/PR ready, or updating an existing MR/PR each needs its own instruction. An operator `n` to MR/PR creation stands for that branch until the operator raises it again.
- The one update that belongs to delivery is the sync after a later push: when the pushed branch already has an open MR/PR, bring its title and description in line with the full branch diff as part of the same delivery, under the same confirmation mode as the commit and push — automatic on a feature branch, or included in the same approval prompt when one is needed. Decide the update when the commit is planned, so it travels with the commit. The host-specific MR/PR skill defines how; on GitHub without one, follow "Sync after a later push" in `references/github-pr.md`.

## Cross-Repository Order

When one task's changes span several repositories, deliver them in dependency order.

- Deliver the depended-on repository first, and open its MR/PR before the dependent one's.
- In the dependent MR/PR description, add `Depends on <URL>` naming the upstream MR/PR, so the reviewer merges them in order.
- When the dependent change needs the upstream change merged first — such as a lockfile or pin updated to the upstream merge commit, or a reference to content that exists only after the merge — do not create it yet. End with the remaining work, its start condition (for example "PR #12 is merged"), and what the operator can say to start it. Asking about it in advance changes nothing, because neither answer makes the condition true.

## Confirmation Required

Ask one y/n before the first step these cases cover. Enumerate the steps and show the exact commit message, and for an MR/PR that follows, its exact title, description, and target branch.

- A direct commit or push to the default branch in a repository that `git-guard` exempts — no hook stands between that commit and the default branch.
- A push to a public host such as github.com — pushed content is published at once and may stay cached or indexed after deletion.
- Force push or any destructive push operation.
- A push when no remote is configured (`git remote` is empty) — confirm the remote URL with the user.

## Status Reporting

- Do NOT declare delivery complete while requested work is uncommitted or unpushed
- When reporting intermediate status, explicitly label it: `uncommitted`, `committed locally, unpushed`, or `pushed`
- After delivery, report the committed files, the commit message, the pushed branch, and the MR/PR URL, title, and target branch, so the operator can review afterwards what was not shown in advance

## PII in Commit Messages

- Do NOT include personally identifiable information (names, login IDs, email addresses) in commit messages
- Use role-based or generic descriptions instead of identifiers
