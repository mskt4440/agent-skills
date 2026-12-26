# Model traits for choosing an implementer

Checked on 2026-12-26.
When the configured model is not listed here, or a newer version is out, read the vendor page before relying on a row.

## Which model for which task

| Model | The vendor recommends it for |
| --- | --- |
| Claude Fable 5.2 | The highest capability; agent sessions that run for hours |
| Claude Opus 5.6 | Complex agentic coding, large-scale refactoring, systems engineering |
| Claude Sonnet 5.6 | Well-scoped coding: bug fixes and targeted code generation |
| GPT-6.3 Astra | Hard multi-step work, such as tracing a bug across services and testing the fix |
| GPT-6.2 Sol | Everyday coding and writing |

Sources: https://platform.claude.com/docs/en/about-claude/models/choosing-a-model and https://learn.chatgpt.com/docs/models

## What to put in the brief or check at review

| Implementer | Documented or observed behavior | Precaution |
| --- | --- | --- |
| Codex | Fills behavior the brief leaves open with an assumption (observed in delegations) | Close every boundary in the criteria, and read the assumption list first at review |
| Claude Opus 5.6 | May treat another agent's warning as a rule and leave work unfinished | Separate binding constraints from background cautions |
| Claude Fable 5.2 | Adds to the existing structure, even duplicating code, unless told it owns the code; may end a turn with work remaining, more often at low and medium effort; delegates readily where prompts invite it | Name the helper to reuse or the duplication to remove; check that every criterion was addressed; keep the re-delegation ban |
| Claude Sonnet 5.6 | Sometimes makes unrequested changes and leaves important details out of reports | Compare the diff with the allowed files and the request line by line, and do not rely on the report for what changed |

Sources: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6, https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2, and https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6

The vendor pages describe tendencies in the vendor's own tests, not in this workflow.
There is no record yet that compares implementers on the same task, so do not present a row as a measured difference.
