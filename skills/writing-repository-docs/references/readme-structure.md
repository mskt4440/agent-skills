# README Structure

These norms add to the general norms in `SKILL.md` for the section layout of a repository's top-level README and for keeping it in two languages.
A Terraform module README follows `terraform-module-readme.md` for its layout instead.

The README is written for the person who will use what the repository manages: what they need before using it, how it is deployed, and how to use it.
How to change the repository's contents is secondary, so keep it short and move details to `docs/` or a contributing guide.

## Section layout

Default to these sections in this order, and drop any section that would be empty.

1. Title and one-line description.
   State what the repository is in one sentence directly below the title.
   This sentence is the overview in most READMEs.
2. Language switch line (see Two languages).
3. Overview.
   Add it only when the one-line description leaves out something the reader needs before the other sections, such as what the repository manages beyond its name.
4. Prerequisites.
   List the tools, accounts, permissions, and authentication a user needs before deploying or using it.
   Link a tool the reader may not know.
   State only that a credential is required, not where or how it is stored.
5. Deployment.
   Describe what the reader does after a change is merged until it reaches its target environment or client, such as the CI job that applies it, the mapping between branches and environments, or a manual step in another repository.
6. Usage.
   Show how a user consumes what the repository provides, with the smallest example that works.
   Omit it when it would only describe how an external client or tool behaves.
7. Constraints.
   Follow the constraints norm in `SKILL.md`.
8. Development.
   Give only the commands to run tests and linters, and point to `docs/` or the contributing guide for the change procedure.
9. License.
   Include only for a public repository.

Add a table of contents only when the README exceeds 100 lines.

## What to leave out

- Badges, sponsors, roadmap, and changelog.
  They do not tell a user how to deploy or use the repository.
- Step-by-step procedures for updating the repository's contents.
  Put them in `docs/` or the contributing guide and link them from Development.
- A directory layout.
  The reader sees it by opening the repository.
- Agent instruction files such as `AGENTS.md` and `CLAUDE.md`, and maintenance scripts whose usage is in their own comments.
  The README reader does not act on them.
- A list of the repository's contents that changes whenever an item is added, such as the skills or modules it holds.
  Each addition would require a README update.
- Reasons that the hosting or context already makes obvious, such as why an internal host needs internal authentication.
- Steps every change goes through anyway, such as merging the MR, and sentences that restate the section introduction or the instruction right before them.

## Emphasis by repository type

Put most of the content in the section the reader acts on most often.

- A repository whose contents are deployed to an environment or a client puts it in Deployment.
- A library or tool that the reader calls directly puts it in Usage.

## Two languages

- Keep one file per language: `README.md` in English and `README.ja.md` in Japanese.
  Do not interleave both languages in one file, because it doubles the length a reader has to scan.
- Put the same language switch line directly below the one-line description in both files, linking the other file, such as `English | [日本語](README.ja.md)` and `[English](README.md) | 日本語`.
- Keep the same sections in the same order in both files.
  Use identical code blocks, commands, paths, and values; translate only the prose.
- Update both files in the same commit.
  A change that reaches only one file leaves the other describing a different state.
- For the Japanese file, also apply the `writing-japanese-tech-docs` skill.
  After drafting it, polish it with the `yomiyasu` skill, because a Japanese file written alongside the English one tends to keep English sentence structure.

## Sources

The layout draws on these public README guides and examples:

- standard-readme specification: https://github.com/RichardLitt/standard-readme/blob/main/spec.md
- Make a README: https://www.makeareadme.com/
- Generative AI Use Cases, for the language switch line and a separate Deployment section: https://github.com/aws-samples/generative-ai-use-cases
- Terraform, for stating what the repository contains: https://github.com/hashicorp/terraform
