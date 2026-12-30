---
description: Git workflow, command, destructive-operation, working-directory, repository, and cherry-pick rules
---

# Git

## Development Workflow

- Create the branch and its worktree before the task's first Edit or Write, even when the task edits the branching rules or skill itself.
  **Why:** a detour after plan approval is enough to lose a postponed branch step, and the edits then land on the default branch.
- Use conventional commits for commit messages
- Before the first Edit or Write, read whether the repository allows direct work on the default branch: `git -C <repo> config --get --type=bool hooks.gitguard.allow-default-branch-edit`.
  Only `true` allows it; any other result requires a feature branch and a reviewed merge, also in a personal repository.
  This setting is the single source of truth, so do not list exempt repositories in a rule.
  The chezmoi source tree (`~/.local/share/chezmoi`) is exempt by path, and the `managing-chezmoi-dotfiles` skill owns its delivery.
- After the MR/PR of a branch created for the current work merges, delete that remote branch without asking, as the After merge section of the `managing-git-worktrees` skill describes.
  Delete any other remote branch only after explicit authorization for that exact branch.

## Commands

- Prefer modern subcommands over deprecated aliases (e.g., git switch/restore over git checkout)
- Use `git push` plus the managing-git-delivery skill for PR and issue operations

## Destructive Operations

The shared `git-guard` denies Git operations that can discard working-tree content, refs, stashes, reflogs, or remote refs.
The denial is final even after conversational approval because `PreToolUse` hooks cannot verify that approval.
When one of these operations is necessary, do not retry or bypass the hook; follow the inspection steps and reversible routes its denial lists, then show the operator what will be lost and provide the exact command for manual execution.
**Why:** a `git restore` on a slide JSON discarded a session's worth of hand edits that were never committed, and the discarded diff existed nowhere else.

That paragraph names a category, not a decision procedure, and the category has permitted members — the merged remote-branch cleanup above, and the local `git branch -d` in the `managing-git-worktrees` skill's After merge section.
Never tell the operator that `git-guard` denies a specific command on the strength of the category alone.
Read the guard's own classification for that verb first; run the command and report the denial it actually emitted only when that command is one you are already authorized to run.
The per-verb treatment is not derivable from the wording: `git branch -d` of a merged branch is not denied while `git tag -d` always is, so no "the safe form is allowed" generalization holds.
Predicting a denial hands back work the agent was able to do, and the prediction arrives dressed as a constraint the operator cannot easily challenge.

## Working Directory

- Change another repository, or a worktree outside `$CLAUDE_PROJECT_DIR`, from a new session whose working directory is that working tree.
  Inside Rex, open it as a tab of the current session (`rex window new <name> -c <path>`), not with `rex new`.
  **Why:** a session loads the `AGENTS.md` and `CLAUDE.md` of the repository it started in, not those of the target, so it misses the target's instructions without noticing.
- Before the first change in any working tree other than the current one, read its `AGENTS.md` and `CLAUDE.md` and show the user its branch state, whichever route you take.
- For a worktree inside `$CLAUDE_PROJECT_DIR`, run `cd <path>` as its own Bash call and work from there, so that each commit and push is shown with and judged against the worktree's branch.
  Take the path from `git worktree list`, not from `wt.basedir`, which only affects new worktrees.
- Inspect any other working tree with `git -C <path> ...`, never `cd <path> && git ...`, which triggers a permission prompt.
  Write the path literally, because `git-guard` denies a commit or push whose target sits behind a shell variable, `--git-dir`, or `GIT_DIR`.

## Repository

- Clone with `ghq get`, not `git clone`
- Repository root: determined by `ghq root` output
- Creating or switching worktrees goes through the `managing-git-worktrees` skill — invoke it instead of improvising the commands, and let it resolve paths.

## Cherry-pick

- Do not use cherry-pick to move changes between branches
- Instead, create a new branch from the target base (e.g., main) and redo the changes
- Cherry-pick is only acceptable for hotfix backports where the original commit is well-isolated: `git cherry-pick --no-commit <sha>` applies without conflicts AND touches no file modified by intervening commits
- Redo the changes by editing the files by hand.
  Copying whole files from another commit also brings in their unrelated earlier changes.
