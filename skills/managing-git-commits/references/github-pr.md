# Opening a GitHub PR

Read this when the delivery targets a GitHub repository, before drafting the PR title and body: they are written in the format defined below, and step 5 then passes them to `gh` unchanged — including the exact text shown when the delivery needs a confirmation.

## Title and body

- Title: English, concise (under 70 characters).
- Body: Markdown with two sections:
  - `## Summary` — bullet points of what changed
  - `## Test plan` — verification checklist split into two subsections:

    ```markdown
    ## Test plan
    ### Agent-verified
    - [x] <check> — proves <X>; does not cover <Y>
    ### Human-verified
    - [ ] <check>
    ```

    - `### Agent-verified` lists checks the agent ran in its own session before creating the PR, such as tests, lint, CI-equivalent commands, and read-only inspection. Mark each item `[x]` and state in one line what the check proves and what it does not cover.
    - `### Human-verified` lists checks only the human author can complete on the PR's branch before it is merged, such as real-machine behavior, UI appearance, an environment the branch is already deployed to before the merge (for example, a preview deployment), or an apply on another machine. Leave each item `[ ]`.
    - A Test plan item checks the branch before the merge; it is neither a step that delivers the change nor a check that needs the delivered change. Keep out deployment, publication, and other follow-up steps that run after the merge, such as adding a manifest entry, running `chezmoi apply`, or restarting a client to load the change. Also keep out post-merge checks: a check that needs the merged change to be deployed, published, or loaded first, such as using a skill in a client after the post-merge update, or confirming behavior in the environment that the merge deploys to. Before writing a Human-verified item, ask whether the author can complete it on the branch as it stands; if not, it is a post-merge check. Merging does not depend on these, so listing them as unchecked items makes the PR look unverified; report them to the operator outside the PR instead (see step 4).
    - Every item must be actionable and necessary, and conditional items are left out. Omit a subsection that has no items.
- No personally identifiable information (names, login IDs, email addresses) in the title or body; use role-based descriptions.

## Steps

Run each step as its own invocation.

1. **Confirm the remote holds the pushed tip.** `git rev-parse HEAD` must equal the OID that `git ls-remote --heads origin refs/heads/<branch>` prints. A PR is built from the remote's state, so a missing or older ref makes it describe a diff it does not contain. Stop and report on a mismatch, or on a non-zero `ls-remote` exit, which means the query failed rather than that the branch is absent. Do not push from here.
2. **Check for an open PR from the branch.** `gh pr list --head <branch> --state open --json url`. When it lists one, report its URL and stop: the delivery covers creating a PR, not changing an existing one.
3. **Create the PR.**
    ```
    gh pr create --head <branch> --base <target> --title "<title>" --body-file - <<'EOF'
    <body>
    EOF
    ```
    - `--head` names the branch and skips the push-or-fork prompt `gh` shows when it judges the branch not fully pushed; step 1 has already settled that.
    - `--base` is required here: without it, `gh` falls back to the branch's `gh-merge-base` config and then the repository's default branch, either of which can differ from the intended target.
    - `--body-file -` with a quoted heredoc delimiter keeps the shell from altering `$`, backticks, and `\` in the Markdown body.
4. **Report the PR URL** that `gh pr create` prints, together with the post-merge steps and post-merge checks kept out of the Test plan.
