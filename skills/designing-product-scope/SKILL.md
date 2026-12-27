---
name: designing-product-scope
description: >-
  Settles what a new repository or product is for, or how its purpose or users change, before anything is built: asks for the purpose first, keeps only the decisions that later changes need in docs/PRODUCT.md, checks that document with a fresh reader, and hands the first change over as a task with acceptance criteria.
  Use when the user wants to start a new repository, tool, or service, is unsure what to build, wants to change what an existing one is for or who uses it, or asks to settle a purpose that was never recorded, even when they only say "新しいリポジトリを作りたい", "何を作るか決めたい", "要件を整理したい", "壁打ちしたい", "みんなで使えるようにしたい", or "start a new project".
  Not for ordinary features, fixes, or refactoring, which are planned against the existing docs/PRODUCT.md, and not for wording or trimming a document whose content is settled (see writing-repository-docs).
---

# Designing Product Scope

This skill covers only what a capable agent does not do by itself: start from the purpose, keep the record small, test the record, and stop at a task.
Run the rest of the conversation as you normally would.

For an ordinary feature, fix, or refactoring, plan against the existing `docs/PRODUCT.md` instead.

## Start from the purpose

Ask first what becomes possible, or what stops being a problem, once this exists, and what the user would see when it works.
Ask it before where the data lives, which technology to use, or which approach you recommend, even when a sensible default is at hand: a default answers how to build it and hides that nobody said why.
When the purpose or the users of an existing product change, also settle what must keep working.

Before writing, show what the user said and what you filled in as two separate lists.
Something you took from memory or an earlier session belongs in the second list with its source, because it may be out of date.

## Record only what later changes need

An agent reads a repository document as the current truth, so a record of the discussion that nobody maintains misleads the next change.

| Decision | Place |
| --- | --- |
| Purpose, users, what is not done, priorities, constraints, including the limits the chosen approach sets | `docs/PRODUCT.md`, written with the `writing-repository-docs` skill |
| What must be protected, and which risks are accepted | `docs/SECURITY.md`, only when such decisions exist |
| Acceptance criteria of the first change | The task tracker |
| Why an implementation approach was chosen | A comment next to the code, and the commit message |
| The discussion, and rejected options | Nowhere |

Do not write a requirements document, a design document, an ADR, or a plan file.
Do not create `docs/SECURITY.md` in a public GitHub repository, where a file of that name is shown as the policy for reporting vulnerabilities; tell the user which decisions have no place to go.

## Check the document with a fresh reader

You know what was meant, so you cannot see what the document fails to say.
Give a separate read-only agent only the document and a description of the first change, and have it list every question it would need answered before planning that change.
Reword what the document answers unclearly, leave out what the implementer may decide, and ask the user the rest.
When no separate agent is available, say that this check was not run.

## Hand over

Show the first change as one task with acceptance criteria written as observable behavior, and register it when the user agrees.
When the implementation is delegated, the criteria move into the brief of the `managing-agent-delegation` skill.
Creating the repository and starting the implementation each need the user's request.
