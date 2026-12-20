# Special Targets

Read this file when Step 0 branches to "Repo-Internal" (branch 1) or "Externally-Managed" (branch 2).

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
