"""Build a sample vocabulary theme and lint what build_theme.py generates (development only).

Usage: python3 -I dev/lint_generated.py   (from plugins/anki-notes, after npm ci)

Each template is written to its own .html file for htmlhint-config-lint; the built preview.html
and a --compare page over that build go to dev/lint_pages.mjs, the same preset with the rules
those pages break on purpose turned off; and theme.css is checked with stylelint under dev/stylelintrc.generated.json: build_theme.py writes compact CSS
on purpose, so that config turns off the layout rules and keeps the rest. Nothing is fixed in
place: the templates hold Anki's {{...}} syntax, which formatters don't understand.
"""
import asyncio
import json
import os
import re
import sys
import tempfile

_HERE = os.path.dirname(os.path.realpath(__file__))
_ROOT = os.path.dirname(_HERE)
_BIN = os.path.join(_ROOT, "node_modules", ".bin")


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _template_files(models):
    """{file name: template text} for every card side of every note type."""
    out = {}
    for m in models:
        for t in m["templates"]:
            for side, key in (("front", "question_format"), ("back", "answer_format")):
                out[f"{_slug(m['name'])}-{_slug(t['name'])}.{side}.html"] = t[key]
    return out


async def _run(*cmd):
    p = await asyncio.create_subprocess_exec(*cmd, cwd=_ROOT)
    return await p.wait()


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        build, tpl = os.path.join(tmp, "build"), os.path.join(tmp, "templates")
        script = os.path.join(_ROOT, "skills", "anki-notes", "scripts", "build_theme.py")
        if await _run(sys.executable, "-I", script, os.path.join(_HERE, "theme.json"), build):
            sys.exit("build_theme.py failed")
        pages = [os.path.join(build, "preview.html"), os.path.join(build, "compare.html")]
        if await _run(sys.executable, "-I", script, "--compare", pages[1], build):
            sys.exit("build_theme.py --compare failed")

        def dump():
            with open(os.path.join(build, "models.json")) as f:
                files = _template_files(json.load(f))
            os.makedirs(tpl)
            for name, text in files.items():
                with open(os.path.join(tpl, name), "w") as f:
                    f.write(text)
            return len(files)
        n = await asyncio.to_thread(dump)
        print(f"linting {n} generated templates, preview.html, compare.html and theme.css")
        codes = await asyncio.gather(
            _run(os.path.join(_BIN, "htmlhint-config-lint"), tpl),
            _run("node", os.path.join(_HERE, "lint_pages.mjs"), *pages),
            _run(os.path.join(_BIN, "stylelint"), "--config", os.path.join(_HERE, "stylelintrc.generated.json"),
                 os.path.join(build, "theme.css")),
        )
    sys.exit(1 if any(codes) else 0)


if __name__ == "__main__":
    asyncio.run(main())
