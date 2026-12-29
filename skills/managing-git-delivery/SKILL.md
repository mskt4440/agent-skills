---
name: managing-git-delivery
description: Deliver finished work from a working tree to review — commit, push, and the MR/PR a pushed feature branch needs, including the MR/PR title and description format, keeping an open MR/PR's text in line with later pushes, and the order of MRs/PRs across repositories. Use when the requested implementation work on a feature branch is complete and ready to deliver, and whenever the user asks for a commit, a push, an MR, a PR, or a delivery of changes to the remote (commit, コミット, push, プッシュ, git add, MR作成, PR作成, pull request, merge request, gh pr create). Not for edits that are still in progress, and not for merging, approving, or reviewing an MR/PR.
---

# Git Delivery

This skill covers delivering finished work to review: commit, push, and the MR/PR a pushed feature branch needs.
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

## Checks Before the Commit

Run these checks on the finished change before staging it.

1. Run the checks that cover the changed files: the commands in the repository's own docs (`CLAUDE.md`, `AGENTS.md`, or the README) and the validation steps in the development skill for the language or tool, such as `developing-terraform`.
   When the two differ, follow the repository's docs.
   Report each skipped check with its reason.
2. Unless the change is documentation-only, run the client's own code review on the diff:
   - Claude Code: `/code-review medium`
   - Codex: `codex review --uncommitted`, or `--base <target>` for committed changes. It writes outside the workspace, so request approval to run it outside the sandbox.

   Triage each finding before acting on it: state the concrete condition under which it causes a failure, a frequency from 0 to 10 (0 only when no condition can be stated), and an impact from 1 to 10.
   Fix it when frequency x impact is 20 or more, or when frequency is at least 1 and impact is 8 or more; report the rest with their scores.
   Rerun the affected checks after a fix.
   If the review cannot run, do not replace it with a self-review; report it as not run, with the reason, and continue.

## Execution Model

The sequence runs in the working tree that holds the changes. When that is a linked worktree rather than the checkout the session started in, change into it as its own step first, and keep that move out of the commands below — a directory change carried in the same command as `git commit` or `git push` hides which working tree the commit landed in.

Until the push, the commit is local and amendable, so a `&&` chain — one invocation, not two — publishes it before the result can be looked at, and the correction from then on is a remote rewrite. Issue each step below as its own invocation and inspect its result before the next, whether delivery is automatic or confirmed: having no prompt removes the wait, not the review points.

1. After Checks Before the Commit, `git add <specific paths>` — never `git add .`, `git add -A`, or a directory or wildcard path. A wildcard stages whatever else happens to be dirty in the tree, and the commit then carries changes nobody looked at.
2. `git diff --cached` — inspect ALL staged changes before committing, never limited to specific paths, since the commit will include everything in the index.
3. `git commit -m "..."` — in confirmation mode, use the message shown in the approval.
4. `git push -u origin <branch>` — name the remote and the branch every push. A bare `git push` resolves through configuration the command itself does not show, and on a branch with no upstream it has no target at all.
5. Open the MR/PR, or sync the open one, right after the push (see MR/PR Delivery).

If `git diff --cached` reveals unexpected files (stale stages from earlier work), unstage them with `git restore --staged <paths>` before committing. `--staged` rewrites only the index and leaves working-tree content alone, so it is not the destructive form of `git restore`.

In confirmation mode, a single approval covering multiple steps (e.g. "commit と push してよいですか?" → "y") is sufficient; the prompt enumerates the actions it covers. Do NOT re-confirm in conversation between approved steps.

## MR/PR Delivery

A feature branch exists to reach its target through review, so pushing it and opening its MR/PR are one delivery. This holds in every repository, including those where `git-guard` leaves the default branch unrestricted: the exemption permits direct default-branch work, but a feature branch pushed there still reaches the default branch through review. Only a push of the default branch itself needs no MR/PR; a push to a branch whose MR/PR is already open syncs that MR/PR instead of opening a new one (see Sync after a Later Push).

The one other exception is a branch that the closest repository `CLAUDE.md` or `AGENTS.md` (or equivalent project instructions) says does not go through an MR/PR, such as a per-deck branch that is pushed only as a backup. Push such a branch without opening an MR/PR. The exception removes only the MR/PR step. How the branch later reaches the default branch, such as a local merge, needs its own instruction, and `git-guard` alone decides whether the default branch accepts it; the repository instruction does not authorize that merge.

- **Remote first.** Before creating or syncing, confirm the remote holds the pushed tip: `git rev-parse HEAD` must equal the OID that `git ls-remote --heads origin refs/heads/<branch>` prints. An MR/PR is built from the remote's state, so a missing or older ref makes it describe a diff it does not contain. Stop and report on a mismatch, or on a non-zero `ls-remote` exit, which means the query failed rather than that the branch is absent. Do not push again from here.
- **Target.** Create the MR/PR against the branch's base — the branch it was created from, or the target shown in the approval — and name that target explicitly, because a host default can pick a different base.
- **Tool.** Use the host-specific skill installed for the remote's host when there is one, passing it the title, description, and target written under MR/PR Text. On github.com without one, follow Opening on GitHub. When the host has neither, stop after the push and report the branch as pushed without an MR/PR.
- **Working directory.** Host tools such as `gh` resolve the repository from the current working directory. When the target repository is not the session's working directory, put `cd <absolute-worktree-path> &&` in front of the tool in the same command: a `cd` issued as its own command can be reset by the harness, and the MR/PR is then opened against the session's repository instead.
- **Scope.** Delivery covers commit, push, MR/PR creation, and the sync of an open MR/PR after a later push, and nothing after them: merging, approving, marking the MR/PR ready, or any other change to an existing MR/PR each needs its own instruction, and that other change gets one y/n showing the MR/PR number and the exact fields first. An operator `n` to MR/PR creation stands for that branch until the operator raises it again.
- **Report.** After creating, give the MR/PR URL, the title, description, and target written, and the post-merge steps and post-merge checks kept out of the Test plan.

## MR/PR Text

- Title: English, concise (under 70 characters).
- Body: Markdown with two sections:
  - `## Summary` — bullet points of what changed
  - `## Test plan` — what has been verified and what only the author can still settle, in two subsections. Test plan items below decides which checks go where; omit a subsection that has no items:

    ```markdown
    ## Test plan
    ### Agent-verified
    - [x] <check> — proves <X>; does not cover <Y>
    ### Human-verified
    - [ ] <decision or action> — needs the author because <reason>
    ```

- When the change depends on an MR/PR in another repository, put `Depends on <URL>` at the top of the body (see Cross-Repository Order).
- No personally identifiable information (names, login IDs, email addresses) in the title or body; use role-based descriptions.

### Test plan items

An unchecked item asks for the author's time before the merge, and one the author did not need to receive makes a ready MR/PR look unverified. The agent therefore owns every check by default. Human-verified is not where checks the agent has not run end up; an item belongs there only when the author is the one who can settle it.

Start from what could be wrong with the branch that would change the decision to merge. Take each check for it through these questions in order, and stop at the first yes.

1. **Does it need the change to be merged first?** This covers steps that deliver the change, such as adding a manifest entry, running `chezmoi apply`, or restarting a client, and checks of the delivered result, such as using a skill in a client after the update or confirming behavior in the environment the merge deploys to. Leave it out, and report it to the operator outside the MR/PR.
2. **Does the merge process already settle it?** This covers whether the pipeline or any of its jobs passes, and the author reading the diff. Do not ask the author to confirm these, because they happen whether or not the item is written. A test or lint the agent ran itself is still recorded under Agent-verified, and what a job's output says, such as the content of a plan, goes on to question 3.
3. **Can the agent get the answer?** Run the check before creating the MR/PR and record it under Agent-verified. Judge this by the access the session has, not by where the check runs: running the branch's code, reading a real environment (`terraform state list`, describe and list APIs), and running a command on another host the agent can reach all count. When the obstacle is one the operator can remove, such as an expired sign-in or a command that needs approval, ask for that and then run the check instead of handing the check over. If the operator declines, state the gap in the "does not cover" part of a related item, or in the report when no item is related. When the answer exists only after the MR/PR opens, run the check then and report the result to the operator; writing it into the description follows Scope under MR/PR Delivery. Treat a `terraform plan` that the MR/PR pipeline runs as such an answer even when the session could plan locally: read the job's output after opening, and do not ask for an AWS sign-in to plan beforehand, because the pipeline plans with its own role. When no pipeline job plans the change, the plan stays a check to run before creating the MR/PR.
4. **Otherwise, the author has to settle it.** Either the answer is the author's judgment, such as whether a specific interpretation matches the intent or whether a UI looks right, or the check needs access or equipment the agent cannot get, such as a physical device. Write it under Human-verified.

Many checks mix a fact with a judgment. Settle the fact under question 3 and hand over only the judgment, together with the facts it rests on. For a `terraform plan`, the agent reads the output and lists the resource changes, and the author decides whether those changes are wanted.

- Agent-verified: mark each item `[x]`, and state in one line what the check proves and what it does not cover.
- Human-verified: leave each item `[ ]`, name the specific decision or action, and give the reason it needs the author. A reason that amounts to "the agent did not run it" means the item belongs to question 3.
- Leave out conditional items. Having no Human-verified items is a normal result, so do not add one to fill the subsection.

## Opening on GitHub

Use these when the remote is github.com and no host-specific skill is installed for it. Run each as its own invocation.

1. **Check for an open PR from the branch.** `gh pr list --head <branch> --state open --json number,url`. When it lists one, do not create another; follow Sync after a Later Push.
2. **Create the PR.**
    ```
    gh pr create --head <branch> --base <target> --title "<title>" --body-file - <<'EOF'
    <body>
    EOF
    ```
    - `--head` names the branch and skips the push-or-fork prompt `gh` shows when it judges the branch not fully pushed; the remote check has already settled that.
    - `--base` is required: without it, `gh` falls back to the branch's `gh-merge-base` config and then the repository's default branch, either of which can differ from the intended target.
    - `--body-file -` with a quoted heredoc delimiter keeps the shell from altering `$`, backticks, and `\` in the Markdown body.
3. **Sync an open PR**, when Sync after a Later Push calls for it: read the text with `gh pr view <number> --json title,body,baseRefName`, then write it with `gh pr edit <number> --body-file -` (adding `--title "<title>"` only when the title changes), using the same quoted heredoc.

## Sync after a Later Push

A reviewer reads the MR/PR description as the summary of what merging brings in, so after a commit is pushed to a branch whose MR/PR is already open, the title and description must still describe the full branch diff.

- Compare the current title and description with the full branch diff (`git diff origin/<target>...<branch>`), and rewrite every part that no longer describes it — a Summary missing the new change, or an Agent-verified item whose scope the new commit widened — keeping the MR/PR Text format. When nothing is stale, leave it and say so in the report.
- Decide the update when the commit is planned, not after the push, so the update travels with the commit instead of becoming a separate step.
- The sync runs under the same delivery mode as the commit and push: without a prompt on a feature branch, or inside the same approval prompt, showing the exact fields, when the commit or push needs one.
- Report the MR/PR URL and the fields written, so the operator can review afterwards what was not shown in advance.

## Cross-Repository Order

When one task's changes span several repositories, deliver them in dependency order.

- Deliver the depended-on repository first, and open its MR/PR before the dependent one's.
- In the dependent MR/PR description, add `Depends on <URL>` naming the upstream MR/PR, so the reviewer merges them in order.
- When the dependent change needs the upstream change merged first — such as a lockfile or pin updated to the upstream merge commit, or a reference to content that exists only after the merge — do not create it yet. End with the remaining work, its start condition (for example "PR #12 is merged"), and what the operator can say to start it. Asking about it in advance changes nothing, because neither answer makes the condition true.

## Confirmation Required

Ask one y/n before the first step these cases cover. Enumerate the steps and show the exact commit message, and for an MR/PR that follows, its exact title, description, and target branch.

- A direct commit or push to the default branch in a repository that `git-guard` exempts — no hook stands between that commit and the default branch.
- A push to a public host such as github.com — pushed content is published at once and may stay cached or indexed after deletion.
- Force push or any destructive push operation, except deleting the remote branch of a merged MR/PR in the After merge steps of the managing-git-worktrees skill.
- A push when no remote is configured (`git remote` is empty) — confirm the remote URL with the user.

Text changed after an approval needs a fresh y/n, because the approval covered the text as shown.

## Status Reporting

- Do NOT declare delivery complete while requested work is uncommitted or unpushed
- When reporting intermediate status, explicitly label it: `uncommitted`, `committed locally, unpushed`, or `pushed`
- After delivery, report the committed files, the commit message, the pushed branch, and the MR/PR URL, title, and target branch, so the operator can review afterwards what was not shown in advance

## PII in Commit Messages

- Do NOT include personally identifiable information (names, login IDs, email addresses) in commit messages
- Use role-based or generic descriptions instead of identifiers
