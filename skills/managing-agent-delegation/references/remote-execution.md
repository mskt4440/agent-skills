# Remote execution

Use this when the implementer runs on another host.
Running on a cloud instance is only where the work happens; the limits in When to delegate still decide what the work may do.
Launch with the commands in `launching-implementers.md`, and do not rely on the host's CLI defaults without naming them in the approval.

## Before the launch

- **Authentication.** Two layers expire independently: the connection to the host, such as SSH, and the credentials the implementer uses there, such as those for its model backend. Check both. When a run fails on authentication, find which layer expired before retrying, and do not substitute personal credentials.
- **Worktree.** The path exists, is a linked worktree on the feature branch, and has a clean `git status`.
- **Tools.** Every Done-when command is installed and runs on the host.
- **Access.** The chosen mode can write in the worktree, and has network access if the task needs it, such as for installing dependencies.
- **Brief.** Record its SHA-256 at approval, send it as a file, and compare the hash on the host. On a mismatch, do not launch.

## During the run

- Choose new paths outside the worktree for the log, the report, and the completion marker of each run, so a marker from an earlier run is not mistaken for this one.
- Have the wrapper that starts the implementer write its exit code to the marker after it exits, so a crash also leaves one. Read the report only after the marker exists.
- Let the wrapper save the report from the implementer's output (`-o` for Codex, redirected stdout for Claude Code), because a read-only run cannot write files.
- Set a polling interval and a time limit, and state both in the approval. When the limit passes without a marker, stop the run, collect the log, and report to the operator.

## Collecting and verifying the result

`git diff` leaves out untracked files, so collect both parts:

```bash
git -C <worktree> status --porcelain --untracked-files=all
git -C <worktree> diff --binary HEAD > <patch>
git -C <worktree> ls-files -z --others --exclude-standard | tar -C <worktree> --null -T - -cf <archive>
```

1. Record the SHA-256 of the patch and the archive, and compare them after the transfer.
2. Apply both to your own linked worktree at the same base commit, and confirm that `git status --porcelain --untracked-files=all` lists the same paths there.
3. Run the Done-when commands there. A pass inside the implementer's session is not evidence.
4. Deliver from that worktree, so the commit holds what was reviewed.
