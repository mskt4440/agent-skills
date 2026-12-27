---
name: designing-product-scope
description: >-
  Settles what to build and why through a short dialogue before a new repository or product starts, or before a large change that alters its purpose or its users, and records the result in docs/PRODUCT.md.
  Draws out the purpose, the users, what is deliberately not done, and what wins when goals conflict; checks the document with a fresh reader; and hands the first change over as a task with acceptance criteria.
  Use when the user wants to start a new repository, tool, or service, is unsure what to build, wants to change what an existing one is for, or asks to settle a purpose that was never recorded, even when they only say "新しいリポジトリを作りたい", "何を作るか決めたい", "要件を整理したい", "目的を整理したい", "壁打ちしたい", "start a new project", or "what should this do".
  Not for ordinary features, fixes, or refactoring, which are planned against the existing docs/PRODUCT.md, and not for wording or trimming a document whose content is settled (see writing-repository-docs).
---

# Designing Product Scope

Settle what the repository is for before anything is built, and keep only what later changes need.
Discuss as much as the decision deserves, and record as little as possible: an agent reads a repository document as the current truth, so a record of the discussion that nobody maintains misleads the next change.

## When to run it

Run it when an answer from the user would change what gets built: a new repository or product, a change of purpose or users, or a purpose that was never recorded and that the user asks to settle.
For an ordinary feature, fix, or refactoring, plan against the existing `docs/PRODUCT.md` instead.
When you are unsure which case applies, ask whether the purpose or the users change.

## Where each decision goes

| Decision | Place | Kept until |
| --- | --- | --- |
| Purpose, users, what is not done, priorities, constraints | `docs/PRODUCT.md` | The repository ends |
| What must be protected, and which risks are accepted | `docs/SECURITY.md`, only when such decisions exist | The repository ends |
| Acceptance criteria of the first change | The task tracker | The change is implemented and tested |
| Why an implementation approach was chosen | A comment next to the code, and the commit message | The code is replaced |
| The discussion, and the details of rejected options | Nowhere | The conversation ends |

Do not write a requirements document, a design document, an ADR, or a plan file.

Do not create `docs/SECURITY.md` in a public GitHub repository.
GitHub shows a file of that name as the policy for reporting vulnerabilities, and a list of accepted risks would be published with it.
Tell the user which security decisions have no place to go, and let them decide.

## Workflow

### 1. Look first

Read the existing code, the documents, and the related repositories the user names.
Do not ask what these already answer.
For an existing repository, note where the code and the stated purpose disagree, because that disagreement is a question for the user.

### 2. Ask

Ask one question at a time, and only a question whose answer changes what gets built.
Before asking, name to yourself two answers that would lead to different results; if you cannot, decide it yourself and list it in step 3.

Cover these, in the order the conversation allows:

- **Purpose:** what becomes possible, or what stops being a problem, once this exists.
- **Users:** who uses it, and in what situation.
- **Not done:** what a reader would expect it to do that it will not do, and why.
- **Priorities:** which goal wins when two conflict. Ask with a concrete conflict from this product, such as cost against availability, because an abstract ranking gets an answer that decides nothing.
- **Constraints:** what every later change must respect.

When the user answers with a solution, ask what it is for before accepting it as the purpose.
When the user leaves a question to you, choose, and list the choice in step 3 as yours.
Stop asking when the remaining questions would no longer change what gets built.

### 3. Say it back

Summarize the understanding briefly, in two separate lists: what the user said, and what you filled in.
Ask the user to correct either list.
Something you filled in and never showed as yours would enter the document as the user's decision.

### 4. Choose an approach

Do this only when there is more than one realistic way to achieve the purpose and the choice changes the scope.
Show two or three options with what each gives up, and recommend one.

### 5. Write

Write `docs/PRODUCT.md` with the `writing-repository-docs` skill, which owns its content and format.
Leave out an item the user did not decide and that has no other support, instead of supplying a plausible reason for it.
When the document already exists, change only what the new purpose changes, and remove statements that are no longer true.

When the repository does not exist yet, show the text in the conversation and ask where to put it.
Creating a repository is a separate action that needs the user's request.

### 6. Check with a fresh reader

Give a separate agent only the document and a description of the first change, not this conversation.
A subagent with read-only tools is enough.
Tell it to change nothing, and to list every question it would need answered before it could plan that change.
You know what was meant, so you cannot see what the document fails to say.

Sort its questions:

- **The document answers it.** Reword the passage if it was easy to miss.
- **The implementer may decide it.** Leave it out of the document.
- **Only the user can answer it.** Show these together so the user sees how many remain, then ask them one at a time, and update the document.

One round is enough unless an answer changes the purpose.
If no separate agent is available, say that this check was not run.

### 7. Hand over

Turn the first change into one task in the user's task tracker, with acceptance criteria written as observable behavior.
Show the task before registering it.
Keep the criteria out of `docs/PRODUCT.md`, because they stop being useful once the change is tested.

When the implementation is delegated, use the `managing-agent-delegation` skill, and move the criteria into the brief's `Done when`.
This skill ends here; starting the implementation needs the user's request.
