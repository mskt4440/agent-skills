---
name: managing-git-worktrees
description: "Create a feature branch or sub branch paired with a linked worktree via `git wt` — Conventional Branch names, remote collision detection, explicit start-point pinned as a resolved OID, and clean checks on the source checkout. A feature branch roots at a base branch: the repository's default branch unless the caller names another, such as an environment branch (`sandbox`, `dev`, `prod`) in a repository where the environment name is the branch name. Use before the task's first file edit whenever new work starts, whether a single agent (form i) or parallel subagents (form ii). Also covers cleanup after the MR merges — syncing the MR's target branch, removing the worktree, deleting the merged local and remote branches, and reading the result of the pipeline the merge started. Triggers on branch, ブランチ, worktree, git wt, git switch -c, git worktree add, 開発開始, plan承認, 実装開始, subagent 並列, sub branch, base branch, 起点ブランチ, 環境ブランチ, env branch, sandbox, マージ後, 後片付け, git worktree remove, git branch -d."
---

# managing-git-worktrees

Create a new branch paired with a linked worktree from an explicit, verified start-point.

`git-wt` ( https://github.com/k1LoW/git-wt ) is the creation tool. It is assumed present — install and shell integration are covered in `README.md`.

## Naming Convention

Follow [Conventional Branch]( https://conventional-branch.github.io/ ):

```
<type>/<short-description>
```

Types:
- `feat/` — new feature
- `fix/` — bug fix
- `docs/` — documentation only
- `refactor/` — code restructuring
- `chore/` — maintenance tasks
- `test/` — adding or fixing tests

Descriptions use kebab-case. Keep them short (2-4 words).

## Usage forms

The skill supports two forms; both create a branch and a linked worktree in one atomic operation. Detached HEAD is a Non-goal — the skill never creates a worktree without a new branch, and it never offers a plain `git switch -c` path on the default checkout, where a switch silently publishes the branch's content to anything reading that checkout from outside.

- **(i) Single agent** — one session works on one feature branch paired with one worktree.
- **(ii) Parallel subagents** — multiple subagents or sessions each work on their own sub branch paired with their own worktree, all rooted at the same parent feature branch.

A branch created in form (i) is a **feature branch** — start-point: its **base branch**, which is the repository's default branch (`origin/HEAD`, typically `origin/main`) unless the caller names another branch.
A branch created in form (ii) is a **sub branch** — start-point: its parent feature branch.

## Collision detection

With a start-point present, `git wt` refuses a branch that already exists locally, but it never consults the remote. Check the remote here. The local ref is checked later, immediately before creation, because its state at that moment is what tells a leftover from a pre-existing branch.

Verify the branch name is not present on the remote AND that the remote query itself succeeded:

```
if ! out=$(git ls-remote --heads origin refs/heads/<type>/<short-description>); then
    exit 1  # fail-closed: remote query failed (SSH / DNS / auth)
fi
if [ -n "$out" ]; then
    exit 1  # fail-closed: branch already exists on origin
fi
```

`git ls-remote --heads` exits `0` when the query succeeds regardless of whether the branch exists, so the second check decides by *output*. A non-zero exit means the remote query itself failed (SSH / DNS / auth) and MUST NOT be interpreted as "no collision" — treating a network failure as an absence of remote branches would silently allow a local branch to be created that shadows an existing remote one.

## Start-point resolution

The start-point is pinned by resolving a ref to a concrete OID once, verifying it against the source checkout, and passing that fixed OID to `git wt`. This closes the TOCTOU window between "we checked" and "we created" and never allows an implicit HEAD to determine the start-point.

### Feature branch (form i)

Start-point: the **base branch** — the branch the new feature branch roots at. Settle which branch that is before running anything:

- The default base is the repository's default branch (`origin/HEAD`, typically `origin/main`), which applies whenever the caller names no base.
- An explicit base is any branch the caller names. Repositories where the environment name is the branch name need this: merging into `sandbox` / `dev` / `prod` deploys to that environment, so the environment branch is the integration tip while the default branch is a stable snapshot behind it. A branch rooted at the default branch there starts from content the target environment does not run and opens its MR against the wrong branch.

Never infer the base from the current HEAD, from repository config, or from an environment name that merely appears in the request — an inferred base silently decides what the new branch contains, and the caller never sees the decision to correct it. When the request names a target environment but no base branch, ask which branch to root at before creating: both the default branch and the environment branch are plausible bases there, and only the caller knows which one this work belongs on.

The two bases verify differently, because the default branch is checked out in the main checkout while an environment branch usually is not checked out anywhere.

#### (i-a) Default branch base

Source checkout: the default branch checkout (the main checkout). Start-point: the remote's default branch HEAD after fetch.

1. **Determine the default branch name** from the local symbolic ref:
    ```
    DEFAULT_BRANCH=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's|^origin/||')
    [ -n "$DEFAULT_BRANCH" ] || exit 1  # fail-closed: origin/HEAD undefined
    ```
2. **Verify the default checkout is currently on `$DEFAULT_BRANCH`**:
    ```
    [ "$(git -C <default-checkout> rev-parse --abbrev-ref HEAD)" = "$DEFAULT_BRANCH" ] || exit 1
    ```
3. **First clean check** (immediately before OID resolution) — `git -C <default-checkout> status --porcelain --untracked-files=all` must produce empty stdout. Non-empty → **fail-closed**.
4. **Fetch the default branch**:
    ```
    git fetch origin "$DEFAULT_BRANCH" || exit 1  # fail-closed on fetch error
    ```
5. **Pin the start-point OID** from `FETCH_HEAD`. `FETCH_HEAD` is set atomically by `git fetch` in step 4 and reflects exactly the tip that was just fetched, regardless of whether `refs/remotes/origin/$DEFAULT_BRANCH` was opportunistically updated:
    ```
    PINNED_OID=$(git rev-parse FETCH_HEAD)
    ```
6. **Verify the local default checkout HEAD equals `PINNED_OID`**:
    ```
    [ "$(git -C <default-checkout> rev-parse HEAD)" = "$PINNED_OID" ] || exit 1
    ```
    A mismatch means the local default branch is out of date or diverged — **fail-closed**. The operator resolves manually: fast-forward if behind (`git -C <default-checkout> merge --ff-only "$PINNED_OID"` — use the pinned OID directly rather than `origin/$DEFAULT_BRANCH`, which the explicit-refspec fetch above may not have opportunistically updated), or investigate if diverged. A `git pull` is the wrong instrument here even where it would fast-forward: it fetches again, so it can land the default branch on a tip newer than `$PINNED_OID` and fail this same check on the retry.

#### (i-b) Explicitly named base branch

Source checkout: the worktree that has the base branch checked out, if any. When no worktree holds it, there is no source checkout and the pinned remote tip is the whole start-point. The main checkout is deliberately not the source checkout here: its working tree contributes no content to a branch rooted at another branch's remote tip, so gating on its state would reject unrelated work in progress without protecting anything.

1. **Fetch the base branch.** This doubles as the existence check: `git fetch` exits non-zero (`fatal: couldn't find remote ref <name>`, exit 128) when the remote has no such branch, so a mistyped or not-yet-pushed environment name stops here instead of silently falling back to another base.
    ```
    git fetch origin "$BASE_BRANCH" || exit 1  # fail-closed: fetch failed or base absent on origin
    ```
2. **Pin the start-point OID** from `FETCH_HEAD`, which holds exactly the tip step 1 fetched:
    ```
    PINNED_OID=$(git rev-parse FETCH_HEAD)
    ```
3. **Guard the local ref** when one exists. A local `$BASE_BRANCH` whose OID differs from the remote tip is ahead (carrying commits that a branch cut from the remote tip would silently leave behind), behind, or diverged, and guessing which of those it is would decide the new branch's content on no evidence:
    ```
    if LOCAL_BASE=$(git rev-parse --verify --quiet "refs/heads/$BASE_BRANCH"); then
        [ "$LOCAL_BASE" = "$PINNED_OID" ] || exit 1  # fail-closed: local base differs from origin tip
    fi
    ```
    Absence of the local ref is not a failure: a worktree created from the remote tip needs no local branch of that name. The operator resolves a mismatch by fast-forwarding the local base to `$PINNED_OID` when it is merely behind, or by investigating and pushing when it is ahead.
4. **Locate the worktree holding the base branch**, if any. Prefix-strip rather than extract a field, so a worktree path containing spaces stays intact:
    ```
    BASE_WT=$(git worktree list --porcelain | { cand=
        while IFS= read -r line; do
            if [ "${line#worktree }" != "$line" ]; then cand=${line#worktree }
            elif [ "$line" = "branch refs/heads/$BASE_BRANCH" ]; then printf '%s\n' "$cand"; break
            fi
        done
    })
    ```
5. **First clean check**, which applies only when `$BASE_WT` is non-empty: `git -C "$BASE_WT" status --porcelain --untracked-files=all` must produce empty stdout. Non-empty → **fail-closed**, for the reason form (ii) gates the parent worktree: uncommitted work on the base is not inherited by a branch cut from the base's committed tip, so the new branch would start from a base state the operator does not actually have. With `$BASE_WT` empty there is no working tree to check.

### Sub branch (form ii)

Source checkout: the parent feature worktree. Start-point: the parent feature branch (local ref).
The skill does NOT check remote synchronization for sub branches: the parent feature branch may be local-only, or ahead of or behind the remote, and creation proceeds from the local ref anyway.

1. **First clean check** (immediately before OID resolution) — `git -C <parent-feat-worktree> status --porcelain --untracked-files=all` must produce empty stdout. Non-empty → **fail-closed**.
2. **Pin the start-point OID** once from the parent feature branch:
    ```
    PINNED_OID=$(git rev-parse <parent-feat-branch>)
    ```
3. **Verify the parent feature worktree is actually checked out on `<parent-feat-branch>`** (not on a sibling branch or detached HEAD that happens to share the OID). Symbolic-ref comparison forces branch identity, not just OID equality:
    ```
    [ "$(git -C <parent-feat-worktree> symbolic-ref --short HEAD 2>/dev/null)" = "<parent-feat-branch>" ] || exit 1
    [ "$(git -C <parent-feat-worktree> rev-parse HEAD)" = "$PINNED_OID" ] || exit 1
    ```
    Any mismatch → **fail-closed**. A sibling branch or detached HEAD at the same OID would pass a plain `rev-parse HEAD` check while making the earlier clean check apply to the wrong worktree; the symbolic-ref check closes that hole.

## Config gate

`git wt` inherits its whole behaviour from `wt.*` git config, so the procedure decides every setting that bears on its guarantees. Anything a flag can override is overridden on the invocation; anything a flag cannot override is rejected here:

```
# First porcelain line is always the main working tree. Prefix-strip it rather than extracting
# a field, which would truncate a main-checkout path containing spaces.
MAIN_CHECKOUT=$(git worktree list --porcelain | sed -n '1s|^worktree ||p')
BASEDIR=.worktrees
git -C "$MAIN_CHECKOUT" check-ignore -q "$BASEDIR/" || exit 1  # fail-closed: basedir not gitignored
for KEY in wt.hook wt.copy wt.symlink; do
    [ -z "$(git config --get-all "$KEY")" ] || exit 1  # fail-closed: list-valued, no per-invocation override
done
```

`BASEDIR` is a literal, not a config read. The creation command passes `--basedir="$BASEDIR"`, so the layout stays at `.worktrees/<type>/<short-description>/` whether or not `wt.basedir` is configured — an environment that has only installed `git-wt` per `README.md` works unchanged, and `git-wt`'s own `.wt` default never applies.

That directory must still be gitignored in the main checkout. If it is not, creation immediately makes the main checkout dirty (`?? .worktrees/`), which any subsequent invocation of this skill will reject at its clean check. Resolve the main checkout explicitly — the parent feature worktree's `.gitignore` (form ii) is not authoritative.

The three rejected keys are list-valued, and a flag of the same name appends to the configured list instead of replacing it, so no invocation can neutralize them:

- `wt.hook` runs commands after the worktree exists, so a failing hook exits non-zero with the branch and worktree already created. That forfeits "stop before any side effect", and the skill stops before starting instead. `git -c wt.hook=` does not help — the configured values stay in effect.
- `wt.copy` copies matching gitignored and untracked files into the new worktree even with every boolean copy source disabled, so the new branch would not start from the pinned OID's content alone.
- `wt.symlink` shares a directory with the source checkout instead of copying it, which breaks the isolation form (ii) depends on.

The operator resolves any of these by unsetting the key for this repository.

Settings a flag does override need no gate: `wt.relative`, `wt.copymodified`, `wt.copyuntracked`, and `wt.copyignored` are all pinned on the invocation (see Atomic creation).

## Atomic creation

Re-run the same clean check on the source checkout (default checkout for form (i-a), the base branch's worktree for form (i-b) when one holds it, parent feature worktree for form (ii)) — the "second clean check": `git -C <source-checkout> status --porcelain --untracked-files=all` must still produce empty stdout. Non-empty → **fail-closed** (a concurrent modification landed between OID resolution and worktree creation).

Form (i-b) with the base branch checked out nowhere has no working tree to re-check. What can have moved there is the ref, so re-verify that instead, in the same position and with the same outcome:

```
if LOCAL_BASE=$(git rev-parse --verify --quiet "refs/heads/$BASE_BRANCH"); then
    [ "$LOCAL_BASE" = "$PINNED_OID" ] || exit 1  # fail-closed: local base moved since the pin
fi
```

Order matters: that check is the last statement before `git wt`, after the pre-state checks rather than before them. Any gate placed after it would widen the window it exists to close. A window between the check and the command itself remains, and this skill takes no lock to close it.

Pass the pinned OID as the SECOND positional argument — `git wt [flags] <branch> <start-point>`, target name first. `git wt` has no subcommands, so a command-looking word becomes a branch name: `git wt help` creates a branch called `help`. Run bare `git wt` to list worktrees.

The flags pin every overridable setting: `--nocd` puts the path on stdout, `--relative=false` keeps that path at the worktree root, `--basedir` fixes the layout without reading config, and the three `--copy*=false` flags keep source-checkout content out of the new worktree. Capture stdout into a variable rather than piping directly to `tail`, so that a non-zero exit from `git wt` is not masked by the exit status of `tail`:

```
BRANCH=<type>/<short-description>
TARGET_PATH="$MAIN_CHECKOUT/$BASEDIR/$BRANCH"

# Pre-state: neither the branch nor the target path may exist yet.
if git rev-parse --verify --quiet "refs/heads/$BRANCH" >/dev/null; then
    exit 1  # fail-closed: local branch already exists
fi
if [ -e "$TARGET_PATH" ] || [ -L "$TARGET_PATH" ]; then
    exit 1  # fail-closed: target path occupied (-L also rejects a dangling symlink, which -e misses)
fi
# Every ancestor that already exists must be a real directory. A file or dangling symlink at
# `.worktrees/<type>` makes both tests above false on the leaf, which cannot exist beneath it.
ANCESTOR=$(dirname "$TARGET_PATH")
while [ "$ANCESTOR" != "$MAIN_CHECKOUT" ]; do
    if [ -e "$ANCESTOR" ] || [ -L "$ANCESTOR" ]; then
        { [ -d "$ANCESTOR" ] && [ ! -L "$ANCESTOR" ]; } || exit 1  # fail-closed: ancestor is not a real directory
    fi
    ANCESTOR=$(dirname "$ANCESTOR")
done

# Reached only after git wt exited 0, which with a start-point present means this run created
# the branch. Name only the worktree Git itself has registered for that branch.
report_created() {
    # Prefix-strip, not field extraction: a worktree path containing spaces would truncate.
    # `if`, not `case`: a case pattern's `)` inside `$( )` depends on the shell parsing
    # command substitution recursively, so this form keeps `)` out of the substitution.
    WT_FOR_BRANCH=$(git worktree list --porcelain | { cand=
        while IFS= read -r line; do
            if [ "${line#worktree }" != "$line" ]; then cand=${line#worktree }
            elif [ "$line" = "branch refs/heads/$BRANCH" ]; then printf '%s\n' "$cand"; break
            fi
        done
    })
    if [ -n "$WT_FOR_BRANCH" ]; then
        echo "created $BRANCH at $WT_FOR_BRANCH but verification failed — remove that worktree and the branch before retrying" >&2
    else
        echo "created $BRANCH but verification failed and no worktree is registered for it — inspect before retrying" >&2
    fi
    exit 1  # fail-closed
}

# Second clean check — the LAST gate before creation, so that no other check can run after it.
# Form (i-b) with no worktree on the base branch substitutes the ref re-check shown above.
[ -z "$(git -C <source-checkout> status --porcelain --untracked-files=all)" ] || exit 1  # fail-closed

if ! WT_OUT=$(git wt --nocd --relative=false --basedir="$BASEDIR" \
        --copymodified=false --copyuntracked=false --copyignored=false \
        "$BRANCH" "$PINNED_OID"); then
    # git wt failed: this run may have created the branch (occupied path) or a concurrent
    # session may have won the name. Ownership is NOT provable, so do not direct a removal.
    if git rev-parse --verify --quiet "refs/heads/$BRANCH" >/dev/null; then
        echo "$BRANCH now exists while this run failed — inspect it before retrying; it may belong to a concurrent session" >&2
    fi
    exit 1  # fail-closed
fi
# Progress output goes to stderr, so the last stdout line is the path — empty without --nocd.
WT_LAST_LINE=$(printf '%s\n' "$WT_OUT" | tail -1)
[ -n "$WT_LAST_LINE" ] || report_created  # test emptiness first: git -C "" resolves to the CWD
WORKTREE_PATH=$(git -C "$WT_LAST_LINE" rev-parse --show-toplevel) || report_created
# Symref, not the OID alone: in form (i-a) the main checkout HEAD equals $PINNED_OID and would pass.
[ "$(git -C "$WORKTREE_PATH" symbolic-ref --short HEAD)" = "$BRANCH" ] || report_created
[ "$(git -C "$WORKTREE_PATH" rev-parse HEAD)" = "$PINNED_OID" ] || report_created
```

Stopping before any side effect holds for the refusals `git wt` raises before it starts (existing branch, existing worktree), and the pre-state check above turns the occupied-path case into one of those. It does not hold for a failure raised once creation is under way: an occupied path reached through a race, a failing `wt.hook`, or an internal error can leave the branch created. Those paths report the observed state and stop; only a failure after `git wt` exited 0 names the worktree for removal, because only then is this run provably its creator.

Race between OID resolution and worktree creation is caught by the second clean check. Concurrent updates to the parent feature branch during parallel sub-branch creation are NOT prevented by this skill — a sub branch can start from a parent tip another session has already moved past, so serialize work that depends on the parent's state instead of creating those sub branches in parallel.

## After creation

- Run all subsequent commands and file edits against `$WORKTREE_PATH` — do NOT edit inside the source checkout. Enter the worktree as its own step and issue later commands from there, so each one is judged against the new branch. Carrying `-C "$WORKTREE_PATH"` on every command is not a substitute: `commit` and `push` accept only a literal path in that selector, and a variable there leaves the mutation's target unstated.
- When the base branch is not the default branch, the MR for this branch targets the base branch. Name that target explicitly at MR creation, because the MR default is the repository's default branch, and an unnamed target there silently proposes merging environment-bound work into the stable snapshot.
- To re-open an existing branch later, `git wt <existing-branch>` is a switch (the operator's shell integration performs the `cd`). Verify existence first via `git rev-parse --verify --quiet refs/heads/<branch>` — without a start-point argument, a typo silently creates a new branch from the current HEAD instead of switching.

## Workflow

0. **Timing** — before the task's first file modification, immediately after the implementation plan is approved.
1. **Choose form (i) or (ii)** and compose `<type>/<short-description>`. For form (i), settle the base branch in the same step: the default branch unless the caller named another, and ask which branch to root at when the request names a target environment but no base.
2. **Collision check** — verify the remote does not already own the branch name (see Collision detection).
3. **Start-point resolution** —
    - Form (i-a), default branch base: read `origin/HEAD` for the default branch name; verify the default checkout is on that branch; run the **first clean check** on the default checkout; fetch the branch; pin `FETCH_HEAD` as `PINNED_OID`; verify the local default-branch HEAD equals `PINNED_OID`.
    - Form (i-b), explicitly named base branch: fetch the named base, whose failure also covers its absence on the remote; pin `FETCH_HEAD` as `PINNED_OID`; require any local ref of that name to equal `PINNED_OID`; locate the worktree holding the base and run the **first clean check** on it when one exists.
    - Form (ii): run the **first clean check** on the parent feature worktree; pin the parent feature branch as `PINNED_OID`; verify the parent worktree HEAD equals `PINNED_OID`.
4. **Config gate** — verify `.worktrees/` is gitignored in the main checkout and that `wt.hook`, `wt.copy`, and `wt.symlink` are unset.
5. **Pre-state check** — verify the local branch is absent, the target path is free, and every existing ancestor of it is a real directory.
6. **Second clean check, then atomic creation** — verify the source checkout is still clean as the last gate before creating, then run `git wt` with `--nocd --relative=false --basedir=.worktrees --copymodified=false --copyuntracked=false --copyignored=false`, normalize the returned path to the worktree root, and verify the worktree is on the new branch at `PINNED_OID`. A failure of the command itself reports the observed state; a failure after it succeeded names the created worktree for removal.
    - Form (i-b) with no worktree on the base branch has no working tree to re-check; re-verify that the local base ref still equals `PINNED_OID` in that position instead.
7. **Direct all subsequent work at `$WORKTREE_PATH`**.

## After merge

Once the MR/PR has merged on the remote, bring its target branch up to date locally, remove what this skill created, and read the result of the pipeline the merge started. The target is the branch the MR/PR merged into: the default branch, or the base branch named at creation, such as an environment branch. Run the steps in order, each as its own invocation.

1. **Leave the feature worktree and sync the target branch.** Leave in every case, because step 2 removes this worktree. Then sync according to where the target is checked out:
    - **Target is the default branch.** Move into the main checkout and run `git pull` there. A `git switch` to it from the feature worktree fails, because Git refuses a branch checked out by another worktree.
    - **Target is checked out in another worktree.** Locate that worktree the way (i-b) step 4 does, move into it, require `git status --porcelain --untracked-files=all` to print nothing, and run `git pull` there. The clean check keeps the pull from merging into uncommitted work.
    - **Target is checked out nowhere.** Move into the main checkout. When a local `<target>` exists, run `git fetch origin <target>:<target>`: it advances the local ref by fast-forward only and touches no working tree. Git rejects a non-fast-forward update and refuses a branch checked out in a worktree; stop and report on either. When no local `<target>` exists, there is nothing to sync. Do not run `git pull origin <target>` in the main checkout — it merges the target into the default branch.

    In every case, do not replay the merge with `git merge origin/<target>` or `git fetch` + `git merge FETCH_HEAD`: the merge commit already exists at the remote tip, and a local re-merge adds a redundant merge commit and diverges local history from the remote.
2. **Remove the linked worktree** with `git worktree remove <absolute-worktree-path>`. `git branch -d` refuses while a worktree has that branch checked out, so this comes first. Never add `--force` or `-f`: if plain removal refuses, inspect that worktree and preserve or resolve its changes, because forcing it discards uncommitted work.
3. **Delete the local branch** with `git branch -d <branch>`, run directly rather than handed to the operator, from the checkout that holds the target: the main checkout for the default branch, or the target's worktree. Once the remote branch is gone, git's own `-d` check compares the branch with the current HEAD, so running it from a checkout of a different branch reports "not fully merged" even when the target contains every commit. `git-guard` applies its own containment check on top. When git or `git-guard` refuses, follow the steps in a guard denial, keep the branch, and report it; never force the delete with `-D`. When the target is checked out nowhere, no checkout can pass git's check, so keep the branch and report it without running the command.
4. **Delete the remote branch** without asking, when it was created for this work and its MR/PR has merged. Any other remote branch needs the operator's authorization for that exact branch. Run these from the main checkout:
    - Run `git fetch origin`, so that a commit pushed to the branch after the merge is seen, then `git ls-remote --heads origin refs/heads/<branch>`. When the query succeeds and prints nothing, the host already deleted the branch, so skip the rest of this step.
    - Keep the branch when an open MR/PR targets it, because that MR/PR would lose its base.
    - Run `git push origin --delete <branch>`. `git-guard` allows it only when the default branch contains the branch's tip, so it refuses after a squash merge or a merge into another branch. When it refuses, keep the branch and report it; do not delete it through the host's API instead.
5. **Read the pipeline the merge started**, when the CI definition, including any template it includes, runs one for a push to the target branch. A merge can deploy, and a failed deployment is otherwise noticed only when someone uses the environment. Use the host-specific skill for the remote's host when there is one.
    - Take the pipeline whose commit is the merge commit rather than the branch's latest one, which can belong to a later merge, and wait until it finishes.
    - When it ran `terraform apply`, read the job log and report how many resources were added, changed, and destroyed. The apply can plan again instead of reusing the plan reviewed in the MR/PR, so compare the two and report any difference.
    - When a job failed, report the failing part of its log and the pipeline URL, then stop. An apply that failed partway may have changed some resources already, so leave rerunning, reverting, or fixing it to the operator's decision.
