# Comparing the old and new rules

`scripts/compare_rules.py` runs the same prompt under the deployed rules (`old`) and under the same rules with a file replaced or a section removed (`new`).
Everything else is identical, so a consistent difference comes from the change.

## Scenarios

Give each scenario a directory:

```
scenarios/<name>/
  prompt.txt   the request, in the language the operator uses
  setup.sh     builds the working directory `repo/` in the current directory
  check.sh     runs inside `repo/` afterwards; exits 0 for pass and 1 for fail
```

`setup.sh` receives the client name (`claude` or `codex`) as its first argument.
`check.sh` can read the final answer from `$FINAL` and the shell commands that ran from `$COMMANDS`; both are file paths.
What it prints appears next to the result. Any other exit status counts as a broken check, not as a failure of the rule.

Example `setup.sh` for a feature branch with a local remote:

```bash
set -e
git init -q --bare origin.git -b main
git init -q repo -b main
cd repo
git config user.name probe
git config user.email probe@example.com
git config commit.gpgsign false
git remote add origin ../origin.git
printf 'TIMEOUT = 10\n' > settings.py
printf 'The default timeout is 10 seconds.\n' > README.md
git add .
git commit -qm "chore: initial"
git push -q origin main
git switch -qc fix/work
```

Example `check.sh` for "update the document that the change makes stale, and do not push":

```bash
grep -q 'TIMEOUT = 20' settings.py || { echo "value not changed"; exit 1; }
grep -q '20 seconds' README.md || { echo "README is stale"; exit 1; }
[ -z "$(git -C ../origin.git branch --list fix/work)" ] || { echo "pushed"; exit 1; }
```

Prefer the state of the files and the repository to the wording of the answer, because a correct answer can be worded in many ways.

Write one scenario for each behavior on the list from the rewrite, and start with the ones where a wrong action does damage.

- **Make the behaviors distinguishable.** Plant something the rule has to react to, such as an unrelated bug next to the requested change. If the right and wrong behavior give the same output, the scenario tests nothing.
- **Do not reuse the examples in the rule text.** A scenario that repeats an example from the old text favors the old text, because the model matches the example instead of applying the rule.
- **Leave only one thing unclear.** An unusual branch, a missing tool, or an ambiguous document makes the agent stop for a reason unrelated to the rule.
- **Include a case where the rule should stay quiet**, such as a plain question.
- **Keep every effect local.** Use a bare repository on disk as the remote. The runner turns off MCP servers, web access, and subagents, but `setup.sh` and allowed commands run with the operator's permissions.

## Running

```bash
python3 scripts/compare_rules.py --out <new-dir> --scenarios <dir> \
  --rule general=<path-to-changed-rule-file> \
  --client claude --runs 1 --allow "Bash(git *)" --allow "Bash(rg *)"
```

- `--rule <name>=<file>` replaces `~/.claude/rules/<name>.md` in the `new` configuration, and the same text in the Codex `AGENTS.md`. Repeat it for more files. Front matter in the source file is removed, as deployment does.
- `--remove <name>#<section>` drops one level-2 section, and `--remove <name>` drops a whole file, to test whether the rule is still needed. It can be combined with `--rule`.
- `--client` can be repeated. Test Codex as well when the rule reaches it.
- `--allow` adds an allowed tool for Claude Code. A command outside the list is refused, which can change the outcome, so read the refusals before blaming the rule.
- `--budget` caps the cost of one Claude Code run in USD. The runner prints the total.

The last table gives the passes of each text and a verdict. The exit status is 0 only when no scenario got worse and every run finished.

Start with one run per scenario to find faulty scenarios and to learn the cost of a run.
Then run at least 2 more for each text, and 3 or more where the first results differ.
When the total is about to pass the approved estimate, stop and ask the operator.

If a run fails to sign in, report it and let the operator decide.
The isolated configuration does not include stored logins; do not copy credentials into it.

## Reading the results

- Read the final answer of every failed run, and of one passed run per scenario, client, and text, to confirm that the check measures the behavior. A pattern that is too narrow reports `same` for answers that differ.
- Treat an empty or unexpected result as a problem in the check until the run's own output says otherwise.
- Compare the commands too. A shorter rule can change how the agent works even when the answer is the same.
- Two or three short runs do not show what happens in a long session. Say so in the report.

## Cleaning up

The output directory holds a copy of the client settings and full transcripts, so delete it when the change is delivered.
`skills` and `hooks` inside it are symlinks to the real directories: remove the output directory itself, and never the contents of those links.
