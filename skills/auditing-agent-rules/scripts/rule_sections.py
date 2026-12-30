"""Split a rule file into the sections that citations name."""

import re

FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n+", re.DOTALL)
HEADING = re.compile(r"(#{1,6}) +(.+?)\s*$")


def strip_front_matter(text):
    return FRONT_MATTER.sub("", text, count=1)


def headings(text):
    """Return (line index, level, title) for each heading outside code fences."""
    found, fenced = [], False
    for index, line in enumerate(text.splitlines()):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        match = None if fenced else HEADING.match(line)
        if match:
            found.append((index, len(match.group(1)), match.group(2)))
    return found


def section_spans(text):
    """Return (title, start line, end line) for each level-2 section."""
    marks = [h for h in headings(text) if h[1] <= 2]
    ends = [h[0] for h in marks[1:]] + [len(text.splitlines())]
    return [(title, start, end) for (start, level, title), end in zip(marks, ends) if level == 2]


def remove_section(text, title):
    spans = [s for s in section_spans(text) if s[0] == title]
    if len(spans) != 1:
        raise SystemExit(f"error: expected one section named {title!r}, found {len(spans)}")
    lines = text.splitlines(keepends=True)
    return "".join(lines[:spans[0][1]] + lines[spans[0][2]:]).rstrip("\n") + "\n"
