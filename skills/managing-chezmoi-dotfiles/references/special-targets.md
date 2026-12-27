# Special Targets

Read this file when Step 0 branches to "Repo-Internal" (branch 1), "Externally-Managed" (branch 2), or "SUBMODULE" (branch 3), or when a template includes a file from a git submodule.

## Externally-Managed Targets (chezmoiexternal)

Some paths under `~/.local/share/skills/`, `~/.local/bin/`, etc. are fetched from remote archives/git-repos via `.chezmoiexternal.toml` instead of living in the chezmoi source tree.
**Before concluding "this file is not managed by chezmoi", always check both `chezmoi managed` AND the external config.**

```bash
# Fast check: does the target appear in chezmoi managed?
chezmoi managed | rg <path>

# If not found, check external configs (they can be static or templated):
rg -n "<path-fragment>" ~/.local/share/chezmoi/.chezmoiexternal.toml ~/.local/share/chezmoi/.chezmoiexternal.toml.tmpl
```

Externally-managed targets have **no source file under `~/.local/share/chezmoi/`**, and `chezmoi source-path <target>` returns the parent source directory (not a file).
Do NOT use `chezmoi add` / `chezmoi re-add` / direct source-edit flow on these — the correct flow is:

- To update upstream source location / URL: edit `.chezmoiexternal.toml` (or `.tmpl` variant), then `chezmoi apply --refresh-externals <target>`
- To sync latest upstream content: `chezmoi apply --refresh-externals <target>` (bypasses the `refreshPeriod` cache)
- Content changes must be made in the upstream repo, not locally — local modifications are overwritten on refresh

## Submodule-Backed Sources

The chezmoi source repo can take shared content from another dotfiles repository through a git submodule, written `<submodule>` below.
The edit location depends on how the source uses the submodule:

| Source | What to change | Where to edit |
|---|---|---|
| Symlink to a file in `<submodule>` | Any content | The submodule's repository |
| `.tmpl` that reads a file in `<submodule>` with `include` | The included, shared content | The submodule's repository |
| `.tmpl` that reads a file in `<submodule>` with `include` | Lines specific to this template | The `.tmpl`, through the TEMPLATE flow |

To see what a template includes, compare `rg -n 'include' "$(chezmoi source-path <target>)"` with the paths in `git -C ~/.local/share/chezmoi submodule status`.
A symlink source is deployed as a regular file, so the home file does not show that its source is a symlink.

### Change shared content

1. Change the file in the submodule's repository, following that repository's own documentation and review procedure.
   An edit made inside `~/.local/share/chezmoi/<submodule>` is picked up by `chezmoi diff` and `chezmoi apply` even before it is committed, so an apply at this point deploys unreviewed content.
2. After that change is merged, move the pinned commit to the merged one:

   ```bash
   git -C ~/.local/share/chezmoi/<submodule> fetch origin
   git -C ~/.local/share/chezmoi/<submodule> switch --detach <merged-commit>
   ```

3. Run `chezmoi diff` without a target and check the result, because the new commit can change every target that uses the submodule.
   If it fails with `no such file or directory`, a symlink source points at a path the submodule no longer has; correct the link first.
4. Show the unstaged `git diff --submodule=log -- <submodule>` in the chezmoi repo and stop.
   `git diff -- <source>` stays empty for a symlink source, because only the submodule's pinned commit changed.
   After approval, continue with the steps under "After the user approves the displayed diff" in `SKILL.md`, staging `<submodule>` as the exact path.

### Commands that break this setup

- **`chezmoi add` / `chezmoi re-add` on a symlink source**: do not use them.
  They replace the symlink with a regular file and leave the file in the submodule unchanged.
  The autoCommit that follows then fails with `parse error` (exit code 1) and leaves the type change staged.
  To recover, see `references/troubleshooting.md` § "`chezmoi add` or `re-add` replaced a symlink source".
- **`chezmoi add` / `chezmoi re-add` / `chezmoi edit --apply` on any target while a submodule change is uncommitted**: do not use them.
  autoCommit includes the moved submodule commit in its own commit, even when the target is unrelated, so the change skips the diff review.
  `re-add` on a template does this too: it leaves the template as it was and commits only the submodule change.
- **`chezmoi edit` on a symlink source**: it opens the symlink from a temporary directory, where a relative link does not resolve.

### Rename, move, or remove a symlink source

The Rename and Remove flows in `SKILL.md` apply to the symlink itself.
Removing the symlink leaves the file in the submodule.

A relative link stops resolving when the symlink moves to a different directory depth, and `chezmoi diff` then fails for every target.
Recreate the link with the path from its new location.

## Repo-Internal Files (no home target)

Some files live ONLY in the chezmoi source repo and have no corresponding home target.
These files are part of the dotfiles repo's own meta-state, not deployed to `~/`:

- `docs/*.md` (documentation about the repo itself)
- `README.md`
- `.chezmoiexternal.toml` / `.chezmoiexternal.toml.tmpl` (external skill / file declarations)
- `.chezmoiignore`, `.chezmoiremove`, `.chezmoiroot`
- `.chezmoidata/`, `.chezmoitemplates/`
- `run_onchange_*.sh` / `run_once_*.sh` (chezmoi script hooks)
- `.gitlab-ci.yml`, `.editorconfig`, etc. inside the chezmoi repo

These bypass the PLAIN/TEMPLATE decision because there is no home file to sync to or from.
Flow:

1. Edit the file directly under `~/.local/share/chezmoi/` with the write tool
2. (Optional) `chezmoi apply --refresh-externals` if you changed `.chezmoiexternal.toml*` and want to refetch immediately
3. Run targeted checks, show the unstaged `git diff`, and stop for user review
4. After approval, stage exact paths and inspect `git diff --cached`
5. Commit and push only when each action is explicitly authorized

`chezmoi re-add` / `chezmoi add` / `chezmoi edit --apply` do NOT apply here.
autoCommit also does NOT fire — manual git is required.
