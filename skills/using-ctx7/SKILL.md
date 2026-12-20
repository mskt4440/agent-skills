---
name: using-ctx7
description: >-
  Fetches up-to-date OSS library documentation via the Context7 CLI (ctx7).
  Use when the user asks about a library's API, configuration, feature behavior, or wants the latest docs for an OSS tool/framework (npm/pip/brew/cli).
  Trigger on 'ctx7', 'context7', 'library docs', 'API reference', 'ドキュメントを調べて', '使い方を確認', 'latest docs', or when writing code that integrates with a third-party library.
  NOT for internal or private services that Context7 does not index.
metadata:
  tags: ["context7", "ctx7", "documentation", "oss", "library"]
---

# using-ctx7

This skill fetches authoritative OSS library documentation via the `ctx7` CLI.

The full authoritative usage guide from upstream is included under `references/context7-cli/` (SKILL.md + references/docs.md) and is the source of truth for `ctx7 library` / `ctx7 docs` semantics.
Read it when you need specifics on query writing, version-specific IDs, or output formats.

## Scope

Only the `library` and `docs` subcommands are in scope.
Ignore the upstream skill's `ctx7 skills ...` and `ctx7 setup` sections.

The upstream docs under `references/` also describe `ctx7 search`, which the pinned CLI (0.8.2) does not provide yet; stay with `library` and `docs`.

## Local environment

- `ctx7` is installed via `mise` (`npm:ctx7` pinned in `~/.config/mise/config.toml`).
- Invocation: `ctx7 library <name>` / `ctx7 docs <id> "<query>"` from any shell with mise activated.
- No authentication required for `library` / `docs`.
  `ctx7 login` raises rate limits but is optional.
- If `which ctx7` fails, stop and ask the operator to install it; host tool installation is theirs to run.

## Quick reference

```bash
# Step 1: resolve library name to Context7 ID
ctx7 library <name> "<query>"
# e.g. ctx7 library chezmoi "autoCommit trigger conditions"

# Step 2: fetch docs
ctx7 docs <libraryId> "<query>"
# e.g. ctx7 docs /twpayne/chezmoi "autoCommit trigger conditions"
```

Library IDs must start with `/` (e.g. `/facebook/react`, not `facebook/react`).

For detailed guidance on query quality, version pinning, JSON output, and common mistakes, see `references/context7-cli/SKILL.md` and `references/context7-cli/references/docs.md`.

## Gotchas specific to this environment

- npm is configured with `min-release-age=7` in `~/.npmrc`, so a release installs only after it has been public for 7 days.
  Leave upgrades to the operator; when one looks necessary, report the candidate version and its publish date.
- `ctx7 login` opens a browser OAuth flow.
  Skip unless you're hitting rate limits.
- Do not register the `context7` MCP server on any agent — reach the same docs through the CLI above.
