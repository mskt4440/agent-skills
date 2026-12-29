# Comparing the old and new rules

`scripts/compare_rules.py` runs the same prompt under the deployed rules (`old`) and under the same rules with the changed file replaced (`new`).
Everything else is identical, so a consistent difference comes from the change.

## Scenarios

Give each scenario a directory:

```
scenarios/<name>/
  prompt.txt   the request, in the language the operator uses
  setup.sh     builds the working directory `repo/` in the current directory
  check.sh     optional; runs inside `repo/` afterwards and prints `key=value` lines
```

`setup.sh` receives the client name (`claude` or `codex`) as its first argument.
`check.sh` can read the final answer from `$FINAL` and the shell commands that ran from `$COMMANDS`; both are file paths.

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
- `--client` can be repeated. Test Codex as well when the rule reaches it.
- `--allow` adds an allowed tool for Claude Code. A command outside the list is refused, which can change the outcome, so read the refusals before blaming the rule.
- `--budget` caps the cost of one Claude Code run in USD. The runner prints the total.

Start with one run per scenario to find faulty scenarios and to learn the cost of a run.
Then run at least 2 more for each text, and 3 or more where the first results differ.
When the total is about to pass the approved estimate, stop and ask the operator.

If a run fails to sign in, report it and let the operator decide.
The isolated configuration does not include stored logins; do not copy credentials into it.

## Reading the results

- Read the final answers, not only the `key=value` lines. A check that matches a phrase misses the same answer in other words.
- Treat an empty or unexpected result as a problem in the check until the run's own output says otherwise.
- Compare the commands too. A shorter rule can change how the agent works even when the answer is the same.
- Two or three short runs do not show what happens in a long session. Say so in the report.

## Cleaning up

The output directory holds a copy of the client settings and full transcripts, so delete it when the change is delivered.
`skills` and `hooks` inside it are symlinks to the real directories: remove the output directory itself, and never the contents of those links.
