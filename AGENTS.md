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

## Tests

For a skill with `tests/`, run `python3 -m unittest discover -s skills/<name>/tests` and `uvx ruff check skills/<name>/scripts skills/<name>/tests` after changing any script or test.

## Deployment

A task that creates or changes a skill is not complete when its PR merges; it ends once the merged skill is deployed to the clients.
Deploy from a separate session whose working directory is the dotfiles source tree, following the `managing-chezmoi-dotfiles` skill: add a dependency entry to the dotfiles `apm.yml` for a new skill, run the agent-skills-scoped `apm update` for a new or changed skill, and capture the regenerated lockfile.
The deployment happens outside this repository, so this session cannot edit or commit it.
After the post-merge cleanup, open that session from this one instead of handing the request to the operator: start Claude Code in a new terminal tab with the dotfiles source tree as its working directory and the deployment request as its first prompt (in Rex, `rex run -c ~/.local/share/chezmoi --json -- claude "<request>"`), and record the `window_id` it prints.
The request names the merged commit, the new or changed skills, and the steps above; the operator approves each step in that session.
Once that session reports the lockfile pushed, confirm that the client lists the skill.
Then close the deployment tab from this session with `rex window close <window-id>`, using the recorded ID, so finished deployment tabs do not pile up.
Close only the tab this session opened; never close a tab whose ID this session did not record.
The deployment session itself does not open further sessions; it reports back and leaves closing to the session that opened it.

## Safety boundaries

- PR merge is outside automated scope. Agents create PRs (after explicit approval) but never merge them.
- Vendored upstream files are fetched at pinned revisions by `scripts/update-vendored.sh`, which overwrites them on the next fetch. Change the pinned revision in that script instead of editing the vendored files.
