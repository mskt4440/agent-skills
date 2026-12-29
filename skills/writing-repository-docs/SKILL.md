---
name: writing-repository-docs
description: >-
  Content and structure norms for documentation that describes a repository's own system or environment — README.md and files under docs/.
  Decides what to leave out (public facts about external services, tools, or libraries; anything the source already shows; items the reader cannot act on), what each item must state, and how sections, tables, and headings are organized.
  Includes a default README section layout centered on prerequisites, deployment, and usage, rules for keeping the README in both English and Japanese, and extra norms for Terraform module READMEs.
  Use when writing, rewriting, trimming, or reviewing a README or docs/ file in any repository, including writing or updating docs/PRODUCT.md or docs/SECURITY.md, even when the request only says "update the README", "write a README in Japanese and English", or "document this module".
  Not for deliverables whose purpose is to convey public information, such as slides, blog posts, or customer-facing material.
---

# Writing Repository Docs

A repository doc describes the repository's own system or environment.
Record what only this repository can tell the reader: environment-specific values, constraints set by that environment or by a decision made for it, and behavior observed that the public documentation does not cover.
Everything else either lives in a more authoritative place or goes stale.

For a repository's top-level README, also read `references/readme-structure.md` for the section layout and the English and Japanese file pair.
For a Terraform module README, also read `references/terraform-module-readme.md`.
For Japanese prose, also apply the `writing-japanese-tech-docs` skill; it owns sentence-level style such as one sentence per line, terminology consistency, coined terms, and an introductory sentence after each heading, so this skill does not repeat those rules.

## Scope

In scope: README.md and files under docs/ that describe the repository's own system or environment.

Out of scope: deliverables whose purpose is to convey public information, such as slides, blog posts, and customer-facing material.
Those are built from public information, so the rule against restating it does not apply to them.

## What to leave out

- Do not restate public facts about external services, tools, or libraries, such as Region or platform availability, API parameters and responses, default values, version-specific behavior, or pricing.
  Link the source instead, and when a decision depends on such a fact, keep the decision and the link.
  Restated facts go stale as the external side changes, and each change creates a correction task.
- Do not write what the source already shows, such as version constraints, input validation conditions, or derivations that live in code comments.
  Point to the file instead, so there is one place to update.
- Keep the repository's own behavior separate from the external service's behavior, and do not describe the service's side.
- Remove items that give the reader no action to take, such as a caution about a value the inputs cannot change.
- For an unverified matter, keep only the steps to verify it, and do not write proposed future remedies.

## What each item states

- For an out-of-scope item, state only that it is out of scope.
  Do not name where else it is managed, because that invites inconsistent spellings of UI names the repository does not own.
- Limit a constraints section to items that restrict how the configuration is written or what must be prepared before applying it.
  Put operating procedures in the usage section.
- Describe inputs and outputs by their general purpose, not by the one use case at hand when they were introduced.
- Put how to obtain a value next to the place where that value is written, such as a comment in a configuration example.
- State a constraint with where it applies and what is missing there.
  "The attribute does not exist" alone does not tell the reader which resource or interface lacks it.

## Product doc

`docs/PRODUCT.md` tells an agent or a new contributor what the repository is for, so that a planned change fits its purpose.
When the purpose itself is not settled yet, settle it first with the `designing-product-scope` skill.
Keep it within one page and cover only these items:

- the purpose and who uses it
- what the repository deliberately does not do, with the reason
- what takes priority when goals conflict
- constraints that every change must respect

Include a line only when a reader would make a different decision without it.
Do not use requirement IDs, status fields, or checklists.
Put everything else where it is maintained: the reason for a design decision in a comment next to the code and in the commit message, a security decision that the code does not show in `docs/SECURITY.md` (see Security doc), usage in the README, and open questions in the task tracker.
Do not create requirements docs, ADRs, design docs, or a `docs/learnings/` directory for them.

## Security doc

`docs/SECURITY.md` tells an agent or a new contributor which security decisions are already made, so that a planned change does not go against them.
Do not create it in a public GitHub repository, because GitHub treats a file at that path as [the instructions for reporting a vulnerability](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file); tell the user which decisions are left without a place.
Cover only these items:

- what must be protected
- the decisions that a change must keep and the approaches ruled out, with the reason
- the risks that are accepted, with the reason
- what is out of scope

Include a line only when the code and its comments do not show it and a reader would make a different decision without it.
When a reason matters only to someone editing one piece of code, keep it in the comment there, as for any design decision.
Write it here when a change made elsewhere could go against the decision, or when a ruled-out approach has no code to carry a comment.
For how a setting works, point to the file that defines it.
Do not write where a credential is stored or how it is retrieved, because that helps an attacker.
Link the doc from the README and from the code comments where a decision applies.

## Structure

- Do not list synonyms in a section title, such as 「使い方 / 利用方法 / 展開手順」.
- Do not mix a constraint and the setting the caller needs because of it in one item.
- Use a table only when its columns carry meaning.
  If dropping columns leaves it thin, turn it into a bullet list.
- Name paired sections as a pair, such as Inputs and Outputs.
- Keep each table cell's description to one line, and move details to the source with one consistent pointer phrase (for Japanese docs, 「参照のこと」).
- Do not add decorative qualifiers that do not change the meaning, such as 「1 回の呼び出しで」.

## Review

When reviewing an existing doc, check each item against the sections above and report each violation with its location and the norm it breaks.
