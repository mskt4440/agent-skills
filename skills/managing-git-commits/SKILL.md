---
name: managing-git-commits
description: Git commit and push safety rules, including opening the MR/PR that a pushed feature branch needs. Use only when the user explicitly requests a commit, a push, or a delivery of changes to the remote (commit, コミット, push, プッシュ, git add). Not for ordinary editing tasks that merely touch git-managed files.
---

# Git Commit and Push

This skill applies to explicit delivery work: the user has asked to commit, push, or otherwise deliver changes.
Finishing an editing task does not by itself imply a commit or push.

## Commit Messages

- Use conventional commits format
- Write in English

## Branch and Repository Policy

- Commit on the branch the work was prepared on. That is a feature branch unless `git-guard` leaves the repository's default branch unrestricted. Check the current branch before staging.
- `git-guard` alone defines when the default branch is unrestricted, and its per-repository exemption is the operator's authorization for direct default-branch commits. Where the default branch is unrestricted and the work was prepared on it, commit on it; do not create a feature branch just for the commit.
- The closest repository `AGENTS.md` (or equivalent project instructions) can tighten this — an extra review step, a narrower naming rule, a required worktree. It cannot authorize a direct commit to the default branch on its own: a repository claiming a trunk-based flow lifts the feature-branch requirement only where the `git-guard` exemption also applies.
- The managing-git-worktrees skill covers branch creation and naming.

## Execution Model

The sequence runs in the working tree that holds the changes. When that is a linked worktree rather than the checkout the session started in, change into it as its own step first, and keep that move out of the commands below — a directory change carried in the same command as `git commit` or `git push` hides which working tree the commit landed in.

Until the push, the commit is local and amendable, so a `&&` chain — one invocation, not two — publishes it before the result can be looked at, and the correction from then on is a remote rewrite. After a single explicit authorization that covers both commit and push, issue each step below as its own invocation. The steps hold regardless of confirmation mode: an auto-accepting mode removes the prompts, not the review points.

1. `git add <specific paths>` — never `git add .`, `git add -A`, or a directory or wildcard path. A wildcard stages whatever else happens to be dirty in the tree, and the commit then carries changes nobody looked at.
2. `git diff --cached` — show ALL staged changes to the user before committing, never limited to specific paths, since the commit will include everything in the index.
3. `git commit -m "..."` — present the proposed message to the user before running this. The message is the one part of the commit the staged diff does not show.
4. `git push -u origin <branch>` — name the remote and the branch every push. A bare `git push` resolves through configuration the command itself does not show, and on a branch with no upstream it has no target at all.
5. Open the MR/PR for a pushed feature branch right after the push. Create it from the tip just pushed and against the target branch shown in the approval, naming that target explicitly — a host default can pick a different base than the one approved. If a host-specific MR/PR skill is installed for the remote's host, use it; any remote-sync check it runs still applies after the push, and when that check fails, stop and report instead of retrying. On GitHub without such a skill, follow `references/github-pr.md`.

If `git diff --cached` reveals unexpected files (stale stages from earlier work), unstage them with `git restore --staged <paths>` before committing. `--staged` rewrites only the index and leaves working-tree content alone, so it is not the destructive form of `git restore`.

- A single user approval covering multiple steps (e.g. "commit と push してよいですか?" → "y") is sufficient; the approval prompt must enumerate the actions it covers
- Do NOT re-confirm in conversation between approved steps

## MR/PR Delivery

A feature branch exists to reach its target through review, so pushing it and opening its MR/PR are one delivery. This holds in every repository, including those where `git-guard` leaves the default branch unrestricted: the exemption permits direct default-branch work, but a feature branch pushed there still reaches the default branch through review. Only a push of the default branch itself, or of a branch that already has an open MR/PR, needs no new one.

The one other exception is a branch that the closest repository `CLAUDE.md` or `AGENTS.md` (or equivalent project instructions) says does not go through an MR/PR, such as a per-deck branch that is pushed only as a backup. Push such a branch without proposing an MR/PR, and do not ask the follow-up below. The exception removes only the MR/PR step. How the branch later reaches the default branch, such as a local merge, needs its own instruction, and `git-guard` alone decides whether the default branch accepts it; the repository instruction does not authorize that merge.

- Before drafting the approval prompt, load the host-specific MR/PR skill for the remote's host — or `references/github-pr.md` on GitHub without one — and draft the title and description in the format it defines. The approval covers the exact text shown, so a format learned after approval cannot be applied without re-approval.
- When proposing the push of a feature branch that needs an MR/PR, enumerate MR/PR creation in the same approval prompt ("commit, push, and create the MR?") together with the exact title, description, and target branch to be written. The one y/n then also serves as the confirmation a host-specific MR/PR skill asks for.
- When the request named only the commit or only the push, do not stop silently after it. Ask inline with a y/n, showing the same exact fields, for only the steps not yet done — push and MR/PR creation after a commit, MR/PR creation alone after a push. A branch left pushed without an MR/PR otherwise waits until someone asks for each step separately.
- The approval covers the steps it enumerates and nothing after them: merging, approving, or marking the MR/PR ready each needs its own instruction. An `n` to MR/PR creation stands for that branch until the operator raises it again.

## Explicit Confirmation Required Before Push

- Direct push to the default branch (`main`/`master`) of a shared repo
- Pushing a brand-new branch for the first time (no ref for it on the remote yet) — for a feature branch, the MR/PR Delivery approval prompt is this confirmation
- Force push or any destructive push operation
- Remote not configured (`git remote` is empty) — confirm remote URL with the user before pushing

## Status Reporting

- Do NOT declare delivery complete while requested work is uncommitted or unpushed
- When reporting intermediate status, explicitly label it: `uncommitted`, `committed locally, unpushed`, or `pushed`

## PII in Commit Messages

- Do NOT include personally identifiable information (names, login IDs, email addresses) in commit messages
- Use role-based or generic descriptions instead of identifiers
