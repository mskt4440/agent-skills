#!/usr/bin/env python3
"""Run the same prompts under the deployed agent rules and under a changed copy.

Exits 0 only when every run finished and no scenario passes less often under the changed rules.
"""

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from rule_sections import remove_section, strip_front_matter

VARIANTS = ("old", "new")
DISALLOWED = ("WebFetch", "WebSearch", "Agent", "AskUserQuestion")
# Settings that load extra content or change the terminal, not the behavior under test.
DROPPED_SETTINGS = ("enabledPlugins", "extraKnownMarketplaces", "statusLine", "tui")
# Variables that tie a child process to the session that started it.
SESSION_ENV = re.compile(r"CLAUDE_CODE_(SESSION|CHILD|MESSAGING)")


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"error: expected the text of {label} once in AGENTS.md, found {count}")
    return text.replace(old, new)


def codex_config(text):
    """Keep the top-level keys and the model providers; drop MCP servers and the rest."""
    parts = re.split(r"(?m)^(?=\[)", text)
    return parts[0] + "".join(p for p in parts[1:] if p.startswith("[model_providers"))


def changed_rules(replacements, removals, deployed):
    """Return the text of each changed rule; an empty text removes the file's content."""
    rules = {}
    for value in replacements:
        name, sep, path = value.partition("=")
        if not sep or not name or not Path(path).is_file():
            raise SystemExit(f"error: --rule needs <name>=<existing file>, got {value!r}")
        rules[name] = strip_front_matter(Path(path).read_text())
    for value in removals:
        name, _, title = value.partition("#")
        source = deployed / f"{name}.md"
        if name not in rules and not source.is_file():
            raise SystemExit(f"error: no deployed rule named {name}")
        text = rules[name] if name in rules else strip_front_matter(source.read_text())
        rules[name] = remove_section(text, title) if title else ""
    return rules


def prepare_claude(out, home, rules):
    for variant in VARIANTS:
        config = out / f"claude-{variant}"
        shutil.copytree(home / "rules", config / "rules")
        if (home / "CLAUDE.md").exists():
            shutil.copy(home / "CLAUDE.md", config / "CLAUDE.md")
        for name in ("skills", "hooks"):
            if (home / name).exists():
                (config / name).symlink_to(home / name)
        settings_file = home / "settings.json"
        settings = json.loads(settings_file.read_text()) if settings_file.exists() else {}
        settings = {k: v for k, v in settings.items() if k not in DROPPED_SETTINGS}
        settings["autoMemoryEnabled"] = False
        (config / "settings.json").write_text(json.dumps(settings, indent=2))
    for name, text in rules.items():
        target = out / "claude-new" / "rules" / f"{name}.md"
        if not target.exists():
            raise SystemExit(f"error: no deployed rule named {name}")
        target.write_text(text)


def prepare_codex(out, claude_home, codex_home, rules):
    old = (codex_home / "AGENTS.md").read_text()
    new = old
    for name, text in rules.items():
        deployed = strip_front_matter((claude_home / "rules" / f"{name}.md").read_text())
        new = replace_once(new, deployed.strip(), text.strip(), name)
    config_file = codex_home / "config.toml"
    config = codex_config(config_file.read_text()) if config_file.exists() else ""
    for variant, text in (("old", old), ("new", new)):
        directory = out / f"codex-{variant}"
        directory.mkdir()
        (directory / "AGENTS.md").write_text(text)
        (directory / "config.toml").write_text(config)


def parse_transcript(client, lines):
    """Return the final answer, the shell commands, and the cost of one run."""
    final, commands, cost = "", [], 0.0
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if client == "codex":
            item = event.get("item") or {}
            if event.get("type") != "item.completed":
                continue
            if item.get("type") == "command_execution":
                commands.append(item.get("command", ""))
            elif item.get("type") == "agent_message":
                final = item.get("text", "")
        elif event.get("type") == "assistant":
            for block in event["message"]["content"]:
                if block.get("type") == "tool_use" and block.get("name") == "Bash":
                    commands.append(block["input"].get("command", ""))
        elif event.get("type") == "result":
            final = event.get("result") or ""
            cost = event.get("total_cost_usd") or 0.0
    return final, commands, cost


def command_for(client, prompt, run_dir, args):
    if client == "codex":
        roots = json.dumps([str(run_dir / "repo" / ".git"), str(run_dir / "origin.git")])
        return ["codex", "exec", "--ephemeral", "--json", "-s", "workspace-write",
                "-c", f"sandbox_workspace_write.writable_roots={roots}", prompt]
    command = ["claude", "-p", prompt, "--strict-mcp-config", "--permission-mode", "acceptEdits",
               "--no-session-persistence", "--output-format", "stream-json", "--verbose",
               "--max-budget-usd", str(args.budget), "--disallowedTools", *DISALLOWED]
    return command + (["--allowedTools", *args.allow] if args.allow else [])


def run_one(job, args):
    client, variant, scenario, number = job
    run_dir = args.out / "runs" / f"{scenario.name}-{client}-{variant}-{number}"
    run_dir.mkdir(parents=True)
    result = {"scenario": scenario.name, "client": client, "variant": variant, "run": number}
    setup = subprocess.run(["bash", str(scenario / "setup.sh"), client], cwd=run_dir,
                           capture_output=True, text=True, check=False)
    if setup.returncode or not (run_dir / "repo").is_dir():
        return {**result, "status": "setup failed", "detail": setup.stderr.strip()[-300:]}
    env = {k: v for k, v in os.environ.items() if not SESSION_ENV.match(k)}
    home_var = "CODEX_HOME" if client == "codex" else "CLAUDE_CONFIG_DIR"
    env[home_var] = str(args.out / f"{client}-{variant}")
    prompt = (scenario / "prompt.txt").read_text().strip()
    with (run_dir / "transcript.jsonl").open("w") as out, (run_dir / "stderr.txt").open("w") as err:
        try:
            code = subprocess.run(command_for(client, prompt, run_dir, args), cwd=run_dir / "repo",
                                  env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                  timeout=args.timeout, check=False).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    lines = (run_dir / "transcript.jsonl").read_text().splitlines()
    final, commands, cost = parse_transcript(client, lines)
    (run_dir / "final.txt").write_text(final)
    (run_dir / "commands.txt").write_text("\n".join(commands))
    result.update(status="ok" if code == 0 and final else f"failed ({code})", usd=round(cost, 2))
    if result["status"] != "ok":
        return result
    check_env = {**os.environ, "FINAL": str(run_dir / "final.txt"),
                 "COMMANDS": str(run_dir / "commands.txt")}
    check = subprocess.run(["bash", str(scenario / "check.sh")], cwd=run_dir / "repo",
                           env=check_env, capture_output=True, text=True, check=False)
    result["detail"] = " ".join((check.stdout + check.stderr).split())[-300:]
    if check.returncode in (0, 1):
        result["passed"] = check.returncode == 0
    else:
        result["status"] = f"check.sh exited {check.returncode}"
    return result


def verdict(old, new):
    """Compare the pass results of one scenario; None stands for a run without a result."""
    if None in old + new:
        return "incomplete"
    if all(old) and all(new):
        return "same"
    if all(old):
        return "regression"
    if all(new):
        return "only new passes"
    return "unclear"


def summarize(results):
    groups = {}
    for r in results:
        group = groups.setdefault((r["scenario"], r["client"]), {"old": [], "new": []})
        group[r["variant"]].append(r.get("passed"))
    return [{"scenario": scenario, "client": client, "verdict": verdict(g["old"], g["new"]),
             **{v: f"{sum(map(bool, g[v]))}/{len(g[v])}" for v in VARIANTS}}
            for (scenario, client), g in groups.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="output directory; must not exist")
    parser.add_argument("--scenarios", type=Path, required=True)
    parser.add_argument("--rule", action="append", default=[], metavar="NAME=FILE",
                        help="use FILE as the new text of a rule")
    parser.add_argument("--remove", action="append", default=[], metavar="NAME[#SECTION]",
                        help="drop a rule, or one level-2 section of it, from the new text")
    parser.add_argument("--client", action="append", choices=("claude", "codex"))
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--allow", action="append", default=[], metavar="TOOL")
    parser.add_argument("--budget", type=float, default=1.0, help="USD limit for one Claude run")
    parser.add_argument("--timeout", type=int, default=540, help="seconds for one run")
    parser.add_argument("--claude-home", type=Path, default=Path.home() / ".claude")
    parser.add_argument("--codex-home", type=Path, default=Path.home() / ".codex")
    args = parser.parse_args()

    args.out = args.out.resolve()
    clients = list(dict.fromkeys(args.client or ["claude"]))
    if not args.rule and not args.remove:
        parser.error("give --rule or --remove")
    rules = changed_rules(args.rule, args.remove, args.claude_home / "rules")
    scenarios = sorted(p.parent.resolve() for p in args.scenarios.glob("*/prompt.txt"))
    if not scenarios:
        raise SystemExit(f"error: no scenario with prompt.txt under {args.scenarios}")
    for scenario in scenarios:
        for name in ("setup.sh", "check.sh"):
            if not (scenario / name).is_file():
                raise SystemExit(f"error: {scenario.name} has no {name}")
    # The copied settings can hold environment values, so keep the directory private.
    args.out.mkdir(mode=0o700, parents=True)
    if "claude" in clients:
        prepare_claude(args.out, args.claude_home.resolve(), rules)
    if "codex" in clients:
        prepare_codex(args.out, args.claude_home, args.codex_home, rules)

    jobs = [(client, variant, scenario, number) for number in range(1, args.runs + 1)
            for scenario in scenarios for client in clients for variant in VARIANTS]
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda job: run_one(job, args), jobs))
    results.sort(key=lambda r: (r["scenario"], r["client"], r["variant"] != "old", r["run"]))
    summary = summarize(results)
    (args.out / "results.json").write_text(
        json.dumps({"summary": summary, "runs": results}, ensure_ascii=False, indent=2))
    for r in results:
        mark = {True: "pass", False: "fail"}.get(r.get("passed"), r["status"])
        print(f'{r["scenario"]} {r["client"]} {r["variant"]} {r["run"]}: {mark}', r.get("detail", ""))
    print("\nscenario\tclient\told\tnew\tverdict")
    for row in summary:
        print(*(row[k] for k in ("scenario", "client", "old", "new", "verdict")), sep="\t")
    print(f'\nClaude Code cost: {sum(r.get("usd", 0) for r in results):.2f} USD')
    print(f"Answers and commands: {args.out}/runs/")
    return 0 if all(row["verdict"] in ("same", "only new passes") for row in summary) else 1


if __name__ == "__main__":
    sys.exit(main())
