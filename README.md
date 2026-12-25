# agent-skills

Self-authored Agent Skills and shared agent rules for Claude Code and Codex.

English | [日本語](README.ja.md)

## Prerequisites

- Claude Code or Codex.
- [apm](https://github.com/microsoft/apm) to install the skills and rules.
- Some skills need other CLIs at run time.
  See each `SKILL.md` for details.

## Deployment

Each skill is installed by apm as a dependency on its directory under `skills/`.
Add one entry per skill to the apm manifest and install it:

```yaml
dependencies:
  apm:
    - git: mskt4440/agent-skills
      path: skills/<name>
      ref: main
```

```bash
apm install -g
```

The shared agent rules are two apm packages under `rules/`.
`rules/common` holds the rules for both clients, and `rules/codex` holds the guide that tells Codex how to read them.
Add both to the apm manifest, limiting `rules/codex` to Codex:

```yaml
dependencies:
  apm:
    - git: mskt4440/agent-skills
      path: rules/common
      ref: main
    - git: mskt4440/agent-skills
      path: rules/codex
      ref: main
      targets: [codex]
```

`apm install -g` places each rule under `~/.claude/rules/`.
`apm compile -g` then writes the Codex guide and every rule without `applyTo` into `~/.codex/AGENTS.md`.
The guide stays out of Claude only while `~/.claude/CLAUDE.md` is hand-authored, because `apm compile -g` otherwise writes the guide into that file.

The apm lockfile pins each skill and rule package to a commit, so a change merged to `main` reaches the clients only after `apm update -g --yes` is run for the agent-skills packages and the regenerated lockfile is committed.
A rule change reaches Codex only after `apm compile -g` runs again.

## Constraints

- Do not edit a deployed copy directly.
  An edit there makes its files diverge from the hashes that the apm lockfile records.
- A rule without `applyTo` always reaches Codex as well as Claude.
  A per-dependency `targets:` filters `apm install` but not `apm compile -g`, so it cannot keep such a rule out of `~/.codex/AGENTS.md`.
  A rule meant for Claude Code only may still go into `rules/common` when its body states that it applies to Claude Code only, because Codex then reads it but does not act on it.

## Development

After changing a skill that has `tests/`, run its tests and lint:

```bash
python3 -m unittest discover -s skills/<name>/tests
uvx ruff check skills/<name>/scripts skills/<name>/tests
```

To add or change a rule, edit `rules/common/.apm/instructions/<name>.instructions.md`.
Its front matter has a one-line `description:`, and `applyTo:` with comma-separated globs for a rule that applies only to matching files; such a rule reaches Claude only, as `paths:`.

## License

[MIT](LICENSE).
Vendored upstream files keep their own licenses:

- `skills/using-ctx7/references/context7-cli/`: MIT, from [upstash/context7]( https://github.com/upstash/context7 ).
- `skills/writing-japanese-tech-docs/references/upstream.md` and `skills/writing-with-cognitive-rhythm/references/upstream.md`: Unlicense, from public gists by k16shikano.
