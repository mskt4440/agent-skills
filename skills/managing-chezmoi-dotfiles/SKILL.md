---
name: managing-chezmoi-dotfiles
description: >-
  Dotfile management with chezmoi.
  Use when editing, adding, removing, or renaming any chezmoi-managed path under `~/.`, including shell, terminal, editor, and AI-assistant files.
  Also use for source-only files in the chezmoi repository, unmanaged dotfiles that should become managed, skill source classification, `agent-skills.toml` or `apm.yml` publication, client symlink verification, or any request involving chezmoi, templates, add, re-add, or apply.
  Always consult this skill before changing a dotfile because templates require a different edit flow.
  Always check both `chezmoi managed` output AND `.chezmoiexternal.toml` before concluding a dotfile is unmanaged.
---

# Chezmoi Dotfile Management

## Policy Summary

- Dotfiles in this repo are **trunk-based on `main`**.
  Do not create a feature branch or worktree for routine changes in this repository.
- Default to a **review-gated source flow**: edit the chezmoi source on `main`, validate and render it, show the unstaged `git diff`, then stop before staging, committing, or pushing.

## Managed Scope (MUST-manage targets)

The following paths MUST be managed by chezmoi.
Do NOT guess their management state based on what a directory listing or file read shows in the home directory — these are always managed, regardless of what a casual inspection suggests.

| Path pattern | Notes |
|---|---|
| Top-level dotfiles under `~/.` (e.g. `~/.zshrc`, `~/.wezterm.lua`) | See Edit Target section below |

Self-authored skill bodies live in two agent-skills repositories, a public one and a private one, under `skills/<name>/` in whichever repository holds the skill, not in chezmoi, and apm installs them from `private_dot_apm/apm.yml` as copies; see Agent Skill Ownership and Publishing below.
Most third-party skills (`docx`, `pdf`, `playwright-cli`, ...) are installed by apm from `private_dot_apm/apm.yml` as copies under `~/.claude/skills/` and `~/.agents/skills/`; the few that apm cannot deploy live under `~/.local/share/skills/` as chezmoi externals — see the next section.

When creating a NEW file in one of these scopes, use the "Add previously-unmanaged dotfile" flow below.

When editing an EXISTING file, follow the Operations × Flows table below.

## Edit Target: home vs. source

chezmoi manages two locations for each dotfile:

| Location | Example |
|---|---|
| Home (deployed) | `~/.wezterm.lua` |
| Source (chezmoi repo) | `~/.local/share/chezmoi/dot_wezterm.lua` |

`chezmoi apply` is a one-way sync from source → home.
It does **not** mutate source state, so it never fires autoCommit on its own.

## Externally-Managed Targets (chezmoiexternal)

Externally-managed targets (fetched from remote archives/git-repos) have no source file under `~/.local/share/chezmoi/` — do NOT use `chezmoi add` / `re-add` / direct source-edit on them.
**Read `references/special-targets.md` § Externally-Managed Targets** for the full identification and update flow.

## Agent Skill Ownership and Publishing

Use the active product's `skill-creator` for authoring, evaluation, and content structure.
This skill owns source classification, persistence, and publication in this dotfiles repository.

Classify a skill before editing it:

| Kind | Source of truth | Edit and persist |
|---|---|---|
| Self-authored (agent-skills) | `skills/<name>/` in the public or private agent-skills repository that holds the skill, installed by apm from a `private_dot_apm/apm.yml` dependency with `ref: main` | Edit in the agent-skills repository that holds the skill and deliver through an MR/PR; never edit the deployed copies. After the merge, run `apm update -g --yes` naming only the agent-skills packages and capture the lockfile, because the deployed copies stay at the locked commit until then; an unscoped update also rewrites commit-pinned third-party refs |
| Project-local | `<project>/.claude/skills/<name>/` | For a skill used by only one project; edit and deliver in that project's repository |
| Repo-linked | `agent-skills.toml` `source` path under `~/src/` | Edit and deliver from that source repository |
| Custom source path | `agent-skills.toml` `source` path outside `~/src/` | Treat as read-only unless ownership is established |
| Third-party (apm) | `private_dot_apm/apm.yml` dependency and `private_dot_apm/private_apm.lock.yaml` | Edit upstream or change the dependency's `ref`; never edit the deployed copies, which would then diverge from the hashes recorded in the lockfile |
| External archive | `.chezmoiexternal.toml*` entry | Edit upstream or change the external declaration; never edit fetched content |

`agent-skills.toml` is the publication source of truth for Claude and Codex, except for apm-installed skills, whose targets are the per-dependency `targets` in `apm.yml`.
It is source-only, so edit it directly in the chezmoi repository and follow the Repo-Internal flow; persisting a skill does not deliver the manifest change.
An apm-installed skill must not also appear in `agent-skills.toml`: the link script would treat apm's copy as a non-symlink and replace it, and apm refuses to deploy over a symlink.
To add or update one, follow `~/.local/share/chezmoi/docs/external-skills.md` § "apm — third-party の既定", which covers running `apm install -g` and capturing the regenerated lockfile into the chezmoi source; its subsection "agent-skills の自作スキル" covers the SSH dependency form and the post-merge update for agent-skills skills.

To publish a skill that is not apm-installed:

1. Persist the skill at the source selected above.
2. Add or update its `agent-skills.toml` entry with `name`, `targets`, and `source` when the default `~/.local/share/skills/<name>` does not apply.
3. Run `chezmoi apply`; `run_onchange_link-agent-skills.sh.tmpl` creates or repairs the target symlinks and removes stale managed symlinks.
4. Verify each declared target with `readlink`: Claude uses `~/.claude/skills/<name>`, and Codex uses `~/.agents/skills/<name>`.
5. Start a fresh client process and confirm the skill appears with its frontmatter description.

Do not hand-create target symlinks or add per-skill `dot_claude/skills/symlink_<name>.tmpl` files.
If a repo-linked source was absent during the original apply, acquire it with `ghq get`, then render and execute `run_onchange_link-agent-skills.sh.tmpl` as documented in `~/.local/share/chezmoi/docs/external-skills.md`.

## Repo-Internal Files (no home target)

Files that live only in the chezmoi source repo (docs/, README, .chezmoi* configs, run_onchange scripts) bypass the PLAIN/TEMPLATE decision.
**Read `references/special-targets.md` § Repo-Internal Files** for the flow (edit source directly, manual git).
In non-interactive tools, use `chezmoi source-path` rather than `chezmoi cd`, which opens an interactive subshell and appears to hang.

## Commands That AutoCommit

`chezmoi` is configured with `autoCommit = true` and `autoPush = true`, but `autoAdd = false`. autoCommit fires only when chezmoi itself mutates the source state:

| Trigger | autoCommit fires? |
|---|---|
| `chezmoi add <target>` | Yes |
| `chezmoi edit --apply <target>` | Yes |
| `chezmoi re-add <target>` | Yes |
| `chezmoi apply` (without prior source mutation) | No |
| Direct source edit via write tool | No |
| Direct source edit + `chezmoi apply` | No |

These commands bypass the normal pre-commit review window.
Use them only through an explicitly approved optional flow below.
Never run `chezmoi add` or `chezmoi re-add` on a SUBMODULE source (Step 0), and run none of the three on any target while a submodule change is uncommitted.
**Read `references/special-targets.md` § Submodule-Backed Sources** for what they break.

## Step 0: Edit Target Decision (MUST be first)

Before editing any chezmoi-managed dotfile, decide WHERE to edit (home vs. source) using this decision tree.
Getting this wrong can lose home-side edits, break templates, or commit before the user reviews the change.

```
1. Is the path INSIDE `~/.local/share/chezmoi/` (a repo-internal file: docs/,
   README.md, .chezmoiexternal.toml*, run_onchange_*.sh, etc.) with no home
   target?
   → REPO-INTERNAL: edit source directly, then manual git.
     See "Repo-Internal Files" section.

2. Is the target externally-managed (chezmoiexternal)?
   → See "Externally-Managed Targets" section; source-edit NOT applicable

3. Is the source a symlink to a file in a git submodule of the chezmoi repo?
   src=$(chezmoi source-path <target>)
   root=$(git -C "$(chezmoi source-path)" rev-parse --show-toplevel)
   super=$(git -C "$(dirname "$(readlink -f "$src")")" rev-parse --show-superproject-working-tree 2>/dev/null)
   [ -L "$src" ] && [ -n "$super" ] && [ "$super" = "$root" ] && echo SUBMODULE || echo OTHER
   → SUBMODULE: NOT plain, even though step 4 would print PLAIN.
     See `references/special-targets.md` § Submodule-Backed Sources.
   → OTHER (including a symlink that points elsewhere): continue to step 4.

4. Otherwise, check: is the source a .tmpl file?
   chezmoi source-path <target> | grep -q '\.tmpl$' && echo TEMPLATE || echo PLAIN

5a. PLAIN  → edit SOURCE, inspect `chezmoi diff <target>`, apply for local
             verification when useful, then show the unstaged `git diff`.
5b. TEMPLATE → edit SOURCE (`.tmpl` path from `chezmoi source-path`), inspect
               the rendered `chezmoi diff <target>`, apply for local verification
               when useful, then show the unstaged `git diff`.
               If the line to change comes from a submodule file read with
               `include`, edit it in the submodule instead; see
               `references/special-targets.md` § Submodule-Backed Sources.
```

`chezmoi re-add` does NOT handle template substitution for `.tmpl` sources, so templates must be edited at the source.
If the home file already contains the intended change, inspect `chezmoi diff <target>` and explain the capture direction before choosing a flow.
Either transpose the change into the source and preserve the review window, or follow the optional capture flow below.

## Operations × Flows

Pick the row for your operation, then the column for your context (agent / human / template).
These flows do not cover a SUBMODULE source or content that a template includes from a submodule; for those, follow `references/special-targets.md` § Submodule-Backed Sources.

### Edit existing dotfile

Before any flow, read the file and edit the exact lines that need to change.

| Context | Flow |
|---|---|
| Agent, plain file | 1. resolve source with `chezmoi source-path` → 2. edit source → 3. inspect `chezmoi diff <target>` → 4. apply when needed for runtime verification → 5. run targeted checks → 6. show unstaged `git diff -- <source>` and stop |
| Agent, template | 1. resolve the `.tmpl` source → 2. edit source → 3. inspect rendered `chezmoi diff <target>` → 4. apply when needed for runtime verification → 5. run targeted checks → 6. show unstaged `git diff -- <source>` and stop |
| Human, immediate persistence intended | `chezmoi edit --apply ~/.<file>` is available, but it autoCommits and autoPushes |

After the user approves the displayed diff:

1. Apply any source changes not yet deployed and verify `chezmoi diff <target>` is empty.
2. Stage exact paths only and inspect `git diff --cached`.
3. Commit only with explicit authorization.
4. Push only with explicit authorization.

### Optional Home-to-Source Capture

Use `chezmoi re-add` only when an intentional change already exists in a PLAIN home file and the user prefers immediate persistence.
Before running it:

1. Show `chezmoi diff <target>` and explain that re-add captures the home version into source.
2. State that the command will autoCommit and autoPush.
3. Obtain explicit approval for that reviewed change and bundled delivery.

Never run `re-add` after editing source but before applying it: the stale home file can overwrite the source edit.

### Add Previously-Unmanaged Dotfile

For the review-gated flow, prepare the new source entry on `main`, verify its attributes and rendered target with chezmoi, and show the unstaged Git diff before delivery.
Common source naming includes:

- `~/.config/<anything>` → `private_dot_config/...`
- `~/.ssh/<anything>` → `private_dot_ssh/...`
- `~/.<plain-file>` → `dot_<file>`

If attribute inference is ambiguous, prepare the home file and use `chezmoi add --dry-run --verbose <target>` to inspect the planned add.
Running the real `chezmoi add` remains an optional path, but it requires explicit approval after review because it autoCommits and autoPushes.
For a template, use `chezmoi add --template` only under the same approval condition, then make subsequent template edits through the source flow.

### Remove managed dotfile

| Context | Flow |
|---|---|
| Agent | 1. delete the source path with the write tool → 2. show the unstaged diff and stop → 3. after approval, remove the orphaned home file → 4. follow the reviewed manual Git flow |

chezmoi does not auto-delete home files when source is removed.
This is intentional (safety) but means cleanup is two-step.

### Rename or move

| Context | Flow |
|---|---|
| Agent | 1. move the source path without staging it → 2. inspect the rendered target changes → 3. show the unstaged diff and stop → 4. after approval, apply, remove any orphaned home file, and follow the reviewed manual Git flow |

## Troubleshooting

If any chezmoi command behaves unexpectedly, **read `references/troubleshooting.md`** before retrying.
That file also covers Documentation Maintenance (when to update docs alongside config changes).
