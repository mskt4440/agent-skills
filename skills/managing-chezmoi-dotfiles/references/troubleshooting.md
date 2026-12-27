# Troubleshooting and Documentation Maintenance

Read this file if any chezmoi command behaves unexpectedly before retrying, or when a change may need doc updates.

## apply fails because home and source diverged

If you edited the home file directly but then discovered it's a template, the divergence blocks a subsequent apply.
`--force` discards the home edits, so show the diff and get the user's approval before running it.
Resolve:

```bash
chezmoi diff ~/.<file>          # review the divergence first
chezmoi apply --force ~/.<file> # discards home edits, source wins
```

Then redo your edit on the **source** (the `.tmpl` file).

## `chezmoi re-add` did nothing for a template

Expected.
Templates are not re-added.
Switch to the manual flow.

## `chezmoi doctor` reports errors for `source-dir` and `working-tree`

This happens while a change of a source between symlink and regular file is uncommitted, whether or not it is staged.
Both checks return to `ok` once the change is committed or undone.
If the conversion is intended, continue the reviewed flow and commit it; otherwise see the next section.

## `chezmoi add` or `re-add` replaced a symlink source

The command exits with code 1 and a `parse error`, and `git status --short` in the chezmoi repo shows `T` for the source.
Do not commit this state: the target would no longer follow the file the symlink pointed to.
The regular file now in the source is a copy of the home file, so confirm that the two match before replacing it:

```bash
cd ~/.local/share/chezmoi
diff -u <source> ~/.<file>                         # no output: the home file keeps the content
ln -sfn "$(git show HEAD:<source>)" <source>       # HEAD holds the link destination
git add <source>                                   # clears the staged type change
git status --short                                 # <source> is no longer listed
```

autoCommit may have staged other changes as well, so check the rest of the status output.
Then make the intended change where the symlink points; for a submodule, follow `references/special-targets.md` § Submodule-Backed Sources.

## Skill directory apply failed with "no such file or directory"

When adding a new skill subdirectory that doesn't yet exist in home, run `chezmoi apply` (without a target path) to let chezmoi create intermediate directories.
Targeting a single file under a not-yet-existent directory fails.
A full apply also deploys every other pending source change, so run `chezmoi diff` first and stop if it shows targets unrelated to the new skill.

## `chezmoi diff` shows new differences right after a successful re-add

After a `chezmoi re-add` that itself reported success (commit + push), an immediate `chezmoi diff` may surface fresh differences.
This usually means an editor / linter / Claude Code itself rewrote the home file (e.g. JSON key sort, trailing-newline normalization) AFTER the write tool returned but BEFORE re-add captured the source.
Do not run `chezmoi re-add <file>` again automatically because it creates and pushes another commit.
Inspect and show the new difference, then either transpose it into source through the review-gated flow or obtain explicit approval for another re-add.

If differences keep returning, suspect a process that mutates the home file (background formatter, file-watcher) and stop it before continuing.

## Documentation Maintenance

When a change alters behavior, configuration values, commands, file layout, or workflow that a doc in the chezmoi source repo describes, update that doc in the **same commit**.
This covers value-level edits such as a changed model name or option default, not only additions and renames, because a doc that keeps the old value misleads the next reader as much as a missing doc does.

- Top-level structural changes (new directory, new top-level file, new naming convention) → update `README.md`
- Group-specific changes → update `docs/<group>.md` if it exists
- New group warranting a dedicated doc (non-trivial design, multi-file coordination, non-obvious setup prerequisites) → create `docs/<group>.md`

Before declaring the change complete, search the source repo for the changed identifiers and values to find every doc that describes them.

Each group doc should start with an `<!-- Update when: ... -->` comment listing triggers that should cause it to be revisited; treat those triggers as additional reasons to update the doc.

If no doc needs an update, state that in the commit message.

These doc files (`docs/*.md`, `README.md`) live only in the chezmoi source repo and follow the **Repo-Internal Files** flow: edit source directly under `~/.local/share/chezmoi/`, then manual git.
autoCommit does NOT fire — include the docs in the pre-commit diff review and pair them with the related code change.
