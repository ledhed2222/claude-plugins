"""File reads and writes for the scripts, run off the event loop through asyncio.to_thread."""
import asyncio
import json
import sys


def _read(path):
    if path == "-":
        return sys.stdin.read()
    with open(path) as f:
        return f.read()


def _write(path, text):
    with open(path, "w") as f:
        f.write(text)


async def read_text(path):
    """The file's text; "-" reads stdin."""
    return await asyncio.to_thread(_read, path)


async def read_json(path):
    return json.loads(await read_text(path))


async def write_text(path, text):
    await asyncio.to_thread(_write, path, text)
