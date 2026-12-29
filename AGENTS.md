# Skill naming

Skill names start with a gerund (verb + -ing) prefix, following the naming guidance in [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices#naming-conventions).
Names use only lowercase letters, digits, and hyphens, and are at most 64 characters long.
The skill directory name under `skills/` must equal the frontmatter `name`.

Choose the prefix by what the skill covers:

- `designing-` / `writing-`: norms for producing an artifact.
- `developing-`: development guidelines for a language or IaC tool.
- `managing-`: ongoing procedures over a tool or store, such as chezmoi or Git worktrees.
- `using-`: how to use a specific tool, CLI, or MCP server.
- `reviewing-`: procedures for reviewing an existing artifact and leaving feedback on it.
- `auditing-`: procedures for checking configuration that is always in effect, such as agent rules, and trimming it.

## Local overlays

- Preserve an existing skill's name.
  For a new skill, follow the gerund-prefix naming convention in the Skill naming section of this file.
- Write `description` in third person and include both what the skill does and when it triggers.
- Keep direct references one level from `SKILL.md`.
  Add a contents list to a reference file over 100 lines.
- Run `uv run --with pyyaml python ~/.claude/skills/skill-creator/scripts/quick_validate.py <skill-dir>` before declaring a Claude-published skill ready.
- Name MCP tools by the exact identifier exposed by the active harness, copied from its tool list rather than reconstructed.
- Claude substitutes `$ARGUMENTS`, `$ARGUMENTS[N]`, `$N`, and declared argument names in skill bodies.
  Escape a literal `$` before those forms with one backslash.
- Inside `$( )`, write shell `case` patterns in parenthesized form, such as `(x)`, for compatibility with the shells shipped by macOS.
- Test each Claude model that the skill is intended to support; tuning against one model does not establish behavior for another.

## Rules and skills

Rules point to skills for procedures; skills state their own constraints without pointing back to rules.
A mandatory trigger may appear in both an always-loaded rule and the skill description, but operational steps live in the skill except as allowed below.

When the description alone does not load the skill reliably, add a deterministic trigger before moving steps into a rule:

- A procedure that must run before a command gets a `PreToolUse` hook that denies the call while the procedure's result is missing from it, and names the skill in `permissionDecisionReason`.
  `additionalContext` arrives alongside the tool result, after the command has run, so use it only for guidance that is still useful afterwards.
- A procedure that starts from editing a file may keep its steps in a rule scoped with `applyTo:` to those files (deployed to Claude as `paths:`).

Put operational steps in an always-loaded rule only when neither trigger fits.
**Why:** a path-scoped rule loads only when a matching file is read or written, so a command-started procedure scoped that way is missed whenever the command runs before any matching file is touched; an always-loaded rule spends context in every session.

Claude skill behavior is documented at https://code.claude.com/docs/en/skills.
General authoring guidance is documented at https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices.

## Rule packages

`rules/` holds the shared agent rules as APM packages, one `.apm/instructions/<name>.instructions.md` file per rule.

- `rules/common/` holds the rules for both clients.
  An instruction without `applyTo` reaches Claude as `~/.claude/rules/<name>.md` and Codex compiled into `~/.codex/AGENTS.md`.
  An instruction with `applyTo` reaches Claude only, as a rule scoped with `paths:`.
- A Claude-only rule without a path scope cannot be expressed, because a per-dependency `targets:` filters `apm install` but not `apm compile -g`: a dependency with `targets: [claude]` is still compiled into the Codex `AGENTS.md`.
  Such a rule may still go into `rules/common/` when its body states that it applies to Claude Code only, as `codex-delegation` does, because Codex then reads it but does not act on it.
- `rules/codex/` is the Codex reading guide for the shared rules and is installed with `targets: [codex]`.
  It stays out of Claude only while `~/.claude/CLAUDE.md` is hand-authored: the same `targets:` limit leaves `apm compile -g` free to write the guide into a generated `~/.claude/CLAUDE.md`.

## Tests

For a skill with `tests/`, run `python3 -m unittest discover -s skills/<name>/tests` and `uvx ruff check skills/<name>/scripts skills/<name>/tests` after changing any script or test.

## Deployment

A task that creates or changes a skill or a rule is not complete when its PR merges; it ends once the merged change is deployed to the clients.
Deploy from a separate session whose working directory is the dotfiles source tree, following the `managing-chezmoi-dotfiles` skill: add a dependency entry to the dotfiles `apm.yml` for a new skill, run the agent-skills-scoped `apm update` for a new or changed skill, and capture the regenerated lockfile.
A rule change under `rules/` takes the same agent-skills-scoped `apm update -g` and lockfile capture, and the dotfiles apply step also runs `apm compile -g` to regenerate the Codex `AGENTS.md`.
The deployment happens outside this repository, so this session cannot edit or commit it.
After the post-merge cleanup, open that session from this one instead of handing the request to the operator: start Claude Code in a new terminal tab with the dotfiles source tree as its working directory and the deployment request as its first prompt (in Rex, `rex run -c ~/.local/share/chezmoi --json -- claude "<request>"`), and record the `window_id` it prints.
The request names the merged commit, the new or changed skills or rules, and the steps above.
Before opening the session, ask the operator here for one approval that names each step: the scoped update, the lockfile commit with its exact message, its push, and `chezmoi apply` on this host.
Write the approved steps and the message into the request as approved by the operator, so that the deployment session runs them without asking again.
The approval covers only a lockfile diff that comes from the merged commit; on any other change, a failed step, or a step outside the approval, the deployment session stops and reports.
When it stops with a question, show the question to the operator here and send the operator's answer to that session; do not answer it yourself.
Once that session reports the lockfile pushed, confirm that the client lists the skill, or for a rule, that `~/.claude/rules/` holds it and, when it has no `applyTo`, that `~/.codex/AGENTS.md` contains it.
Then close the deployment tab from this session with `rex window close <window-id>`, using the recorded ID, so finished deployment tabs do not pile up.
Close only the tab this session opened; never close a tab whose ID this session did not record.
The deployment session itself does not open further sessions; it reports back and leaves closing to the session that opened it.

## Safety boundaries

- PR merge is outside automated scope. Agents create PRs (after explicit approval) but never merge them.
- Vendored upstream files are fetched at pinned revisions by `scripts/update-vendored.sh`, which overwrites them on the next fetch. Change the pinned revision in that script instead of editing the vendored files.
