# pyright: basic
"""Check every eval case against the rules in plugins/anki-notes/CLAUDE.md.

Usage: python3 -I check_cases.py

Cases:
- prompt.md has a description and loads exactly ["../.."].
- Every allowed Anki tool is one of anki-notes-mcp-server's anki_* tools.
- Every allowed Anki tool has a mock (the case's or the shared one), so no
  call can reach a real Anki, and every mocked tool is in _tools.json.
- Every case allows Read, or the skill can't open tools.md (read before its
  first Anki call), charters.md, note-types.md, themes.md or media.md.
- An llm grader's focus is last_message, trace or mock_calls (the harness refuses anything else),
  and one with focus: trace is paired with a grader that sees every call
  (tool_used, tool_order, or regex on mock_calls).

- Every extra note type (a folder under skills/anki-notes/note_types/ whose
  type.json isn't "always") has cases tagged type:<id>, among them one tagged
  with each role: role:propose, role:skip, role:fill and role:build.

Mocks: every JSON reply (a whole-file reply, a fixture it loads, or a reply an
agent mock quotes on its own line) has the keys _shapes.json lists for its tool.

Exit 1 on any problem.
"""
import asyncio
import json
import re
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_PLUGINS = '["../.."]'
_TOOL_PREFIX = "mcp__plugin_anki-notes_anki__"
_NOTE_TYPES = _HERE.parent / "skills" / "anki-notes" / "note_types"
_ROLES = ("propose", "skip", "fill", "build")


def tags(case):
    m = re.search(r"(?m)^tags:\s*\[(.*)\]", _frontmatter((case / "prompt.md").read_text()))
    return {t.strip() for t in m.group(1).split(",")} if m else set()


def extra_type_ids():
    return sorted(p.parent.name for p in _NOTE_TYPES.glob("*/type.json") if not json.loads(p.read_text()).get("always"))


def coverage(case_tags, type_ids):
    """Problems for extra types without a case in each role; case_tags is [tags of each case]."""
    out = []
    for i in type_ids:
        have = [t for t in case_tags if f"type:{i}" in t]
        missing = [r for r in _ROLES if not any(f"role:{r}" in t for t in have)]
        if missing:
            out.append(f"note type {i} has no case tagged type:{i} with {', '.join('role:' + r for r in missing)}")
    return out


def _frontmatter(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return m.group(1) if m else ""


def check_case(case, mocked, known):
    out = []
    fm = _frontmatter((case / "prompt.md").read_text())
    if not re.search(r"(?m)^description:\s*\S", fm):
        out.append("prompt.md has no description")
    if not re.search(rf"(?m)^plugins:\s*{re.escape(_PLUGINS)}\s*$", fm):
        out.append(f"plugins must be {_PLUGINS}")

    allowed_list = re.search(r"(?m)^allowed_tools:\s*\[(.*)\]", fm)
    if not re.search(r"\bRead\b", allowed_list.group(1) if allowed_list else ""):
        out.append("allowed_tools must include Read: the skill reads tools.md before its first Anki call")

    own = {p.stem for p in (case / "mocks" / "anki").glob("*.md")}
    allowed = re.search(r"(?m)^allowed_tools:\s*\[(.*)\]", fm)
    tools = re.findall(rf"{_TOOL_PREFIX}(\w+)", allowed.group(1) if allowed else "")
    out += [f"{t} is not an anki-notes-mcp-server tool" for t in tools if not t.startswith("anki_")]
    for tool in tools:
        if tool not in mocked | own:
            out.append(f"{tool} is allowed but has no mock: a call would reach a real Anki")
    for tool in sorted(own - known):
        out.append(f"mocks/anki/{tool}.md: {tool} is not in _tools.json")

    graders = [_frontmatter(g.read_text()) for g in sorted((case / "graders").glob("*.md"))]
    for g in graders:
        focus = re.search(r"(?m)^focus:\s*(\S+)", g)
        if focus and focus.group(1) not in ("last_message", "trace", "mock_calls"):
            out.append(f"an llm grader's focus must be last_message, trace or mock_calls, not {focus.group(1)}")
    sees_calls = any(re.search(r"(?m)^type:\s*(tool_used|tool_order)\b", g)
                     or (re.search(r"(?m)^type:\s*regex\b", g) and re.search(r"(?m)^target:\s*mock_calls\b", g))
                     for g in graders)
    if not sees_calls and any(re.search(r"(?m)^type:\s*llm\b", g) and re.search(r"(?m)^focus:\s*trace\b", g) for g in graders):
        out.append("an llm grader with focus: trace needs a grader that sees every call (tool_used, tool_order or regex on mock_calls)")
    return out


def _rel(path):
    return str(path.relative_to(_HERE.parent)) if path.is_relative_to(_HERE.parent) else str(path)


def replies(mock):
    """(label, parsed JSON) for each JSON reply a mock file can send."""
    text = mock.read_text()
    if text.startswith("---"):  # agent mock: replies are quoted on their own lines
        lines = [l for l in text.splitlines() if l.startswith("{")]
    else:
        lines = [text.strip()]
    out = []
    for line in lines:
        f = re.fullmatch(r"\{\{file:(.+?)\}\}", line)
        if f:
            pattern = re.sub(r"\{input\.\w+\}", "*", f.group(1))
            out += [(_rel(p), p.read_text()) for p in sorted(mock.parent.glob(pattern))]
            continue
        out.append((_rel(mock), line))
    parsed = []
    for label, raw in out:
        try:
            parsed.append((label, json.loads(re.sub(r"\{\{[^}]*\}\}", "x", raw))))
        except ValueError:
            pass  # an error-text reply, or a template line that isn't a full reply
    return parsed


def check_shape(label, reply, shape):
    out = [f"{label}: reply lacks {k!r}" for k in shape.get("keys", []) if not isinstance(reply, dict) or k not in reply]
    for key, item_keys in shape.get("items", {}).items():
        for i, item in enumerate(reply.get(key, []) if isinstance(reply, dict) else []):
            out += [f"{label}: {key}[{i}] lacks {k!r}" for k in item_keys if k not in item]
    return out


async def main():
    suite = _HERE
    shared = suite / "mocks" / "anki"
    tools_text, shapes_text = await asyncio.gather(*(asyncio.to_thread((shared / f).read_text) for f in ("_tools.json", "_shapes.json")))
    tools = json.loads(tools_text)
    known = {t["name"] for t in (tools["tools"] if isinstance(tools, dict) else tools)}
    shapes = json.loads(shapes_text)["tools"]
    mocked = {p.stem for p in shared.glob("*.md")}
    problems = [f"mocks/anki/{t}.md: {t} is not in _tools.json" for t in sorted(mocked - known)]

    cases = sorted(p.parent for p in suite.glob("*/prompt.md"))
    mocks = [m for m in sorted(suite.glob("**/mocks/anki/*.md")) if m.stem in shapes]
    # every case and mock is read in its own thread; results keep their sorted order
    found = await asyncio.gather(*(asyncio.to_thread(check_case, c, mocked, known) for c in cases),
                                 *(asyncio.to_thread(replies, m) for m in mocks))
    for case, msgs in zip(cases, found):
        problems += [f"{case.name}: {m}" for m in msgs]
    case_tags, type_ids = await asyncio.gather(asyncio.gather(*(asyncio.to_thread(tags, c) for c in cases)),
                                               asyncio.to_thread(extra_type_ids))
    problems += coverage(case_tags, type_ids)
    for mock, reps in zip(mocks, found[len(cases):]):
        for label, reply in reps:
            problems += check_shape(label, reply, shapes[mock.stem])

    for p in problems:
        print(p)
    print(f"{len(cases)} cases checked, {len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    asyncio.run(main())
