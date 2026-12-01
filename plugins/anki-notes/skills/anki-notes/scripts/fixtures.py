"""Test support: the saved anki-notes-mcp-server replies in testdata/ and its real tool schemas.

testdata/<op>.json is the reply of the tool testdata/operations.json names for
it. Every call a script plans goes through check_call, which checks it against
the server's saved tools/list (evals/mocks/anki/_tools.json).
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from replies import unwrap

HERE = Path(__file__).resolve().parent
DATA = HERE / "testdata"
_TOOLS_FILE = HERE.parents[2] / "evals" / "mocks" / "anki" / "_tools.json"

OPERATIONS = json.loads((DATA / "operations.json").read_text())["tools"]


def path(op):
    return DATA / f"{op}.json"


def raw(op):
    return json.loads(path(op).read_text())


def load(op):
    """A fixture's payload; a tool-error fixture raises ReplyError."""
    return unwrap(raw(op))


def deck_notes():
    """The fixture deck's notes, read the way format_mix.py reads them."""
    from replies import notes
    return notes([load("deck_notes")])


def tools():
    return {t["name"]: t for t in json.loads(_TOOLS_FILE.read_text())["tools"]}


_JSON_TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "array": list, "object": dict, "null": type(None)}


def _bounds_ok(value, schema):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            return False
        if "maximum" in schema and value > schema["maximum"]:
            return False
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            return False
        if "exclusiveMaximum" in schema and value >= schema["exclusiveMaximum"]:
            return False
    if isinstance(value, (str, list)):
        low, high = ("minLength", "maxLength") if isinstance(value, str) else ("minItems", "maxItems")
        if low in schema and len(value) < schema[low]:
            return False
        if high in schema and len(value) > schema[high]:
            return False
    return True


def _type_ok(value, schema, defs):
    if "$ref" in schema:
        schema = defs[schema["$ref"].split("/")[-1]]
    options = schema.get("anyOf") or [schema]
    for opt in options:
        if "$ref" in opt:
            opt = defs[opt["$ref"].split("/")[-1]]
        t = opt.get("type")
        if t is None:
            return True
        if isinstance(value, bool) and t in ("integer", "number"):
            continue
        if isinstance(value, _JSON_TYPES[t]):
            if not _bounds_ok(value, opt):
                continue
            if t == "array" and "items" in opt:
                return all(_type_ok(v, opt["items"], defs) for v in value)
            if t == "object" and "properties" in opt:
                return not check_args(value, opt, defs)
            return True
    return False


def check_args(args, schema, defs=None):
    """Problems with args against a JSON schema: missing required, unknown or mistyped properties."""
    defs = defs if defs is not None else schema.get("$defs", {})
    props = schema.get("properties", {})
    out = [f"missing required {k!r}" for k in schema.get("required", []) if k not in args]
    for k, v in args.items():
        if k not in props:
            if schema.get("additionalProperties") is False or props:
                out.append(f"unknown argument {k!r}")
        elif not _type_ok(v, props[k], defs):
            out.append(f"{k!r}={v!r} doesn't match its schema")
    return out


def check_call(call):
    """Problems with one planned {"tool", "args"} call against the server's real tool list."""
    known = tools()
    if call["tool"] not in known:
        return [f"{call['tool']} is not a server tool"]
    return [f"{call['tool']}: {p}" for p in check_args(call["args"], known[call["tool"]]["inputSchema"])]


def run_script(name, *args, files=None):
    """Run a script as the skill does (python3 -I), with fixture files copied into a temp dir; names in args are replaced by their paths."""
    with tempfile.TemporaryDirectory() as tmp:
        paths = {}
        for fname, content in (files or {}).items():
            paths[fname] = os.path.join(tmp, fname)
            with open(paths[fname], "w") as f:
                f.write(content if isinstance(content, str) else json.dumps(content))
        argv = [sys.executable, "-I", str(HERE / name)] + [paths.get(a, a) for a in args]
        return subprocess.run(argv, capture_output=True, text=True, cwd=tmp)


def plan_lines(stdout):
    """The JSON call list a planner prints last."""
    return json.loads(stdout.strip().splitlines()[-1])
