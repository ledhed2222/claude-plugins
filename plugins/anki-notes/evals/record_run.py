# pyright: basic
"""Keep a history of eval runs in history.jsonl, and show what moved.

Usage:
  python3 -I record_run.py versions <results dir>
  python3 -I record_run.py add <result.json> [--commit SHA] [--note TEXT]
  python3 -I record_run.py diff [<result.json>]
  python3 -I record_run.py --check

<result.json> is a run's evals/results/<time>/aggregate-result.json, or the
file `claude plugin eval --json <file>` wrote.

add appends one line per run (date, commit, Claude version, cost, arms, per-case
scores and per-case versions) and prints what moved. A case's version is a hash
of its own files and the suite's shared mocks; the skill isn't hashed, since it
is what a run measures. versions writes every case's version to
<results dir>/case_versions.json, and `mise run eval` runs it just before the
harness starts, so add reads the versions the run used from the file next to
<result.json>. Without that file (a run started some other way), add hashes the
cases as they are now and says so. --commit defaults to HEAD, marked "-dirty" when
the plugin has uncommitted changes, since the run measured the working tree.
diff compares a run, or the last recorded one, with the latest earlier score of
each case: overall on the cases both have, and every case whose score changed.
A case whose version differs from its latest earlier run (or that run predates
versions) is listed as changed and left out of the comparison.
A case runs 3 times, so a move of 0.33 or less on one case is often noise;
re-run it before acting on it. --check validates the file (CI).
"""
import asyncio
import hashlib
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_HISTORY = _HERE / "history.jsonl"
_FIELDS = {"started": str, "commit": str, "claude": str, "cost_usd": (int, float), "partial": bool,
          "arms": str, "runs_per_case": int, "scores": dict, "note": str}
_SHARED = _HERE / "mocks"


def _digest(paths):
    h = hashlib.sha256()
    for f in sorted(paths):
        h.update(str(f.relative_to(_HERE)).encode() + b"\0" + f.read_bytes() + b"\0")
    return h


def case_versions(names):
    """{case: 12-hex hash of its files plus the shared mocks}, for cases with a folder here."""
    shared = _digest(p for p in _SHARED.rglob("*") if p.is_file()).hexdigest()
    out = {}
    for name in names:
        folder = _HERE / name
        if folder.is_dir():
            h = _digest(p for p in folder.rglob("*") if p.is_file())
            h.update(shared.encode())
            out[name] = h.hexdigest()[:12]
    return out


async def _load():
    try:
        text = await asyncio.to_thread(_HISTORY.read_text)
    except FileNotFoundError:
        return []
    return [json.loads(l) for l in text.splitlines() if l.strip()]


async def _git(*args):
    proc = await asyncio.create_subprocess_exec("git", "-C", str(_HERE), *args,
                                                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    out, err = await proc.communicate()
    return proc.returncode, out.decode().strip(), err.decode().strip()


async def _head_commit():
    (code, sha, err), (_, dirty, _) = await asyncio.gather(
        _git("rev-parse", "--short", "HEAD"), _git("status", "--porcelain", "--", str(_HERE.parent)))
    if code:
        sys.exit(f"git rev-parse failed: {err}")
    return sha + ("-dirty" if dirty else "")


_VERSIONS_FILE = "case_versions.json"


def all_cases():
    return sorted(p.parent.name for p in _HERE.glob("*/prompt.md"))


async def _run_versions(result_path, names):
    """The versions saved next to a result when its run started, else the cases' current versions."""
    saved = Path(result_path).parent / _VERSIONS_FILE
    try:
        text = await asyncio.to_thread(saved.read_text)
    except FileNotFoundError:
        print(f"no {_VERSIONS_FILE} next to the result: using the cases' current versions, "
              "which may differ from what the run used", file=sys.stderr)
        return await asyncio.to_thread(case_versions, names)
    versions = json.loads(text)
    return {n: versions[n] for n in names if n in versions}


def entry(result, commit, note, versions=None):
    cases = result["cases"]
    both = any(c.get("arms", {}).get("without") for c in cases)
    return {
        "started": result["startedAt"],
        "commit": commit,
        "claude": result.get("claudeVersion", ""),
        "cost_usd": round(result.get("costUsd", 0), 2),
        "partial": bool(result.get("partial")),
        "arms": "with+without" if both else "with",
        "runs_per_case": cases[0].get("runsPerCase", 0) if cases else 0,
        "scores": {c["name"]: round(c["aggregates"]["score"], 4) for c in cases},
        "note": note,
        **({"case_versions": versions} if versions is not None else {}),
    }


def _baseline(history):
    """Latest (score, commit, version or None) of each case across the given runs."""
    out = {}
    for h in history:
        for name, score in h["scores"].items():
            out[name] = (score, h["commit"], h.get("case_versions", {}).get(name))
    return out


def diff(new, history):
    base = _baseline(history)
    versions = new.get("case_versions")
    both = set(new["scores"]) & set(base)
    # an unversioned run (from before versions) compares as it always did
    changed = sorted(n for n in both if versions is not None and base[n][2] != versions.get(n))
    shared = sorted(both - set(changed))
    lines = []
    if shared:
        b = sum(base[n][0] for n in shared) / len(shared)
        a = sum(new["scores"][n] for n in shared) / len(shared)
        passing = (sum(base[n][0] >= 1 for n in shared), sum(new["scores"][n] >= 1 for n in shared))
        lines.append(f"overall on {len(shared)} shared cases: {b:.3f} -> {a:.3f}; passing {passing[0]} -> {passing[1]}")
    for n in shared:
        before, at, _ = base[n]
        after = new["scores"][n]
        if abs(after - before) > 1e-9:
            lines.append(f"  {n:30} {before:.2f} -> {after:.2f}  (was {at})")
    if changed:
        lines.append(f"  changed since their last run, not compared: {len(changed)} case(s)")
        lines += [f"    {n:28} {new['scores'][n]:.2f}  (was {base[n][0]:.2f} at {base[n][1]})" for n in changed]
    for n in sorted(set(new["scores"]) - set(base)):
        lines.append(f"  {n:30} new: {new['scores'][n]:.2f}")
    missing = sorted(set(base) - set(new["scores"]))
    if missing and len(new["scores"]) > 1:
        lines.append(f"  not run: {', '.join(missing)}")
    return lines


def check(history):
    problems = []
    for i, h in enumerate(history, 1):
        for key, kind in _FIELDS.items():
            if not isinstance(h.get(key), kind):
                problems.append(f"line {i}: {key} missing or not {kind}")
        if "case_versions" in h and not isinstance(h["case_versions"], dict):
            problems.append(f"line {i}: case_versions must be an object")
        if any(not isinstance(v, (int, float)) or not 0 <= v <= 1 for v in h.get("scores", {}).values()):
            problems.append(f"line {i}: scores must be numbers from 0 to 1")
    starts = [h.get("started", "") for h in history]
    if starts != sorted(starts):
        problems.append("lines must be in the order the runs started")
    return problems


async def _read_result(path):
    return json.loads(await asyncio.to_thread(Path(path).read_text))


async def _given(value):
    return value


async def main():
    args = sys.argv[1:]
    if args == ["--check"]:
        history = await _load()
        problems = check(history)
        print("\n".join(problems) or f"{len(history)} runs recorded")
        sys.exit(1 if problems else 0)
    if args[:1] == ["versions"] and len(args) == 2:
        out = Path(args[1])
        await asyncio.to_thread(out.mkdir, parents=True, exist_ok=True)
        versions = await asyncio.to_thread(case_versions, all_cases())
        await asyncio.to_thread((out / _VERSIONS_FILE).write_text, json.dumps(versions, indent=1) + "\n")
        print(f"wrote {len(versions)} case versions to {out / _VERSIONS_FILE}")
        return
    if not args or args[0] not in ("add", "diff"):
        sys.exit(__doc__)
    opt = lambda name: args[args.index(name) + 1] if name in args else None  # noqa: E731
    if args[0] == "add":
        if len(args) < 2:
            sys.exit(__doc__)
        commit = _given(opt("--commit")) if opt("--commit") else _head_commit()
        history, result, commit = await asyncio.gather(_load(), _read_result(args[1]), commit)
        new = entry(result, commit, opt("--note") or "", await _run_versions(args[1], [c["name"] for c in result["cases"]]))
        if any(h["started"] == new["started"] for h in history):
            sys.exit(f"run started {new['started']} is already recorded")
        print("\n".join(diff(new, history)))
        history.append(new)
        history.sort(key=lambda h: h["started"])
        await asyncio.to_thread(_HISTORY.write_text, "".join(json.dumps(h, ensure_ascii=False) + "\n" for h in history))
        print(f"recorded run {new['started']} at {new['commit']}")
    else:
        history, result = await asyncio.gather(_load(), _read_result(args[1]) if len(args) > 1 else _given(None))
        if result is not None:
            versions = await _run_versions(args[1], [c["name"] for c in result["cases"]])
            new, earlier = entry(result, "this run", "", versions), history
        elif history:
            new, earlier = history[-1], history[:-1]
        else:
            sys.exit("no runs recorded")
        print("\n".join(diff(new, earlier)) or "nothing to compare")


if __name__ == "__main__":
    asyncio.run(main())
