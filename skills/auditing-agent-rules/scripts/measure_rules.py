#!/usr/bin/env python3
"""Report the size of each rule section and how often past sessions cited it."""

import argparse
import collections
import datetime
import json
import re
import sys
from pathlib import Path

from rule_sections import headings, section_spans, strip_front_matter

CITATION = re.compile(r"([\w.-]+)\.md#")
# A citation may shorten a heading, so accept a unique beginning of this length.
MIN_LABEL = 6
LABEL_END = re.compile(r"[,;(`\n]| - | \u00b7 ")
CODEX_CALLS = ("custom_tool_call", "function_call", "local_shell_call")


def load_rules(directory):
    """Return the measured rows, and a lookup from a cited heading to its row."""
    rows, lookup = [], collections.defaultdict(dict)
    for path in sorted(directory.glob("*.md")):
        text = strip_front_matter(path.read_text())
        lines = text.splitlines(keepends=True)
        spans = section_spans(text)
        first = spans[0][1] if spans else len(lines)
        intro = (path.stem, "(before the first section)")
        rows.append((intro, len("".join(lines[:first]).encode())))
        for index, level, title in headings(text):
            if level == 1:
                lookup[path.stem][title.lower()] = intro
            for name, start, end in spans:
                if start <= index < end:
                    lookup[path.stem][title.lower()] = (path.stem, name)
        rows += [((path.stem, name), len("".join(lines[start:end]).encode()))
                 for name, start, end in spans]
    return rows, lookup


def cited_sections(text, lookup):
    """Yield the section of each citation, or None when it matches no current heading."""
    for match in CITATION.finditer(text):
        rest = text[match.end():].lower()
        # The Codex AGENTS.md joins all rules, so a heading there can belong to any file.
        files = [match.group(1)] if match.group(1) in lookup else (
            list(lookup) if match.group(1) == "AGENTS" else [])
        if not files:
            continue
        hits = [(len(title), section) for name in files
                for title, section in lookup[name].items() if rest.startswith(title)]
        longest = max((length for length, _ in hits), default=0)
        sections = {section for length, section in hits if length == longest}
        label = LABEL_END.split(rest, maxsplit=1)[0].strip()
        if not hits and len(label) >= MIN_LABEL:
            sections = {section for name in files
                        for title, section in lookup[name].items() if title.startswith(label)}
        yield sections.pop() if len(sections) == 1 else None


def read_event(line):
    """Return (timestamp, assistant texts, tool inputs) of one transcript line."""
    try:
        event = json.loads(line)
    except ValueError:
        return "", [], []
    texts, inputs = [], []
    payload = event.get("payload")
    if event.get("type") == "assistant":
        for block in event.get("message", {}).get("content", []):
            if isinstance(block, dict) and block.get("type") == "text":
                texts.append(block["text"])
            elif isinstance(block, dict) and block.get("type") == "tool_use":
                inputs.append("\n".join(str(v) for v in block.get("input", {}).values()))
    elif event.get("type") == "response_item" and isinstance(payload, dict):
        if payload.get("type") == "message" and payload.get("role") == "assistant":
            texts += [c.get("text", "") for c in payload.get("content", [])]
        elif payload.get("type") in CODEX_CALLS:
            inputs.append(str(payload.get("input") or payload.get("arguments")
                              or payload.get("action") or ""))
    return event.get("timestamp") or "", texts, inputs


def scan(paths, lookup, situations, since):
    cites, sessions = collections.Counter(), collections.Counter()
    seen_situations, stamps = collections.Counter(), []
    active = 0
    for path in paths:
        found, dates = set(), []
        with path.open(errors="replace") as lines:
            for line in lines:
                stamp, texts, inputs = read_event(line)
                if stamp < since or not (texts or inputs):
                    continue
                dates.append(stamp)
                for text in texts:
                    for section in cited_sections(text, lookup):
                        cites[section] += 1
                        found.add(section)
                for name, pattern in situations.items():
                    seen_situations[name] += sum(bool(pattern.search(i)) for i in inputs)
        sessions.update(found)
        active += bool(dates)
        stamps += [min(dates), max(dates)] if dates else []
    period = [min(stamps)[:10], max(stamps)[:10]] if stamps else []
    return {"cites": cites, "sessions": sessions, "situations": seen_situations,
            "transcripts": active, "period": period}


def parse_situations(values):
    situations = {}
    for value in values:
        name, sep, pattern = value.partition("=")
        if not sep or not name or not pattern:
            raise SystemExit(f"error: --situation needs <name>=<regex>, got {value!r}")
        situations[name] = re.compile(pattern)
    return situations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", help="YYYY-MM-DD; default is 30 days ago")
    parser.add_argument("--situation", action="append", default=[], metavar="NAME=REGEX",
                        help="count tool calls that match, to see whether a rule had a use")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--claude-home", type=Path, default=Path.home() / ".claude")
    parser.add_argument("--codex-home", type=Path, default=Path.home() / ".codex")
    args = parser.parse_args()

    start = datetime.date.today() - datetime.timedelta(days=30)
    since = args.since or start.isoformat()
    rows, lookup = load_rules(args.claude_home / "rules")
    if not rows:
        raise SystemExit(f"error: no rule files under {args.claude_home / 'rules'}")
    paths = [*(args.claude_home / "projects").rglob("*.jsonl"),
             *(args.codex_home / "sessions").rglob("*.jsonl")]
    result = scan(paths, lookup, parse_situations(args.situation), since)
    sections = [{"file": key[0], "section": key[1], "bytes": size,
                 "citations": result["cites"][key], "sessions": result["sessions"][key]}
                for key, size in rows]
    report = {"since": since, "recorded": result["period"], "transcripts": result["transcripts"],
              "unmatched_citations": result["cites"][None],
              "situations": {name.partition("=")[0]: result["situations"][name.partition("=")[0]]
                             for name in args.situation}, "sections": sections}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    print(f"asked since {since}; records cover {' to '.join(result['period']) or 'nothing'}; "
          f"{result['transcripts']} transcripts; "
          f"{report['unmatched_citations']} citations match no current section")
    print("bytes\tcitations\tsessions\tsection")
    for row in sections:
        print(row["bytes"], row["citations"], row["sessions"],
              f'{row["file"]}.md#{row["section"]}', sep="\t")
    for name, count in report["situations"].items():
        print(f"situation {name}: {count} tool calls")
    return 0


if __name__ == "__main__":
    sys.exit(main())
