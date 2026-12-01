# pyright: basic
"""Read saved anki-notes-mcp-server tool replies, and build tool calls for it.

The scripts never reach Anki themselves: Claude makes every call through the
connected `anki` MCP server and saves the replies' JSON to a scratch file. A
file may hold several replies one after another (every page of a search, say),
and the path "-" reads them from stdin.

Standard library only (Python 3.9+), so it runs in any sandbox.
"""
import asyncio
import json
import sys


class ReplyError(Exception):
    pass


def error_code(error):
    """The server's error code ("DUPLICATE_NOTE", "MEDIA_SYNC_IN_PROGRESS", ...) and details, or (None, {})."""
    text = str(error)
    start = text.find("{")
    try:
        body = json.loads(text[start:]) if start >= 0 else {}
    except ValueError:
        return None, {}
    return (body.get("code"), body.get("details") or {}) if isinstance(body, dict) else (None, {})


def unwrap(obj):
    """The payload of a saved reply: the bare JSON, an MCP tool result, or a JSON-RPC response."""
    if isinstance(obj, dict) and "result" in obj and "jsonrpc" in obj:
        obj = obj["result"]
    if isinstance(obj, dict) and ("content" in obj or "structuredContent" in obj) and set(obj) <= {
            "content", "structuredContent", "isError", "_meta"}:
        text = (obj.get("content") or [{}])[0].get("text", "")
        if obj.get("isError"):
            raise ReplyError(text)
        if obj.get("structuredContent") is not None:
            return obj["structuredContent"]
        return json.loads(text)
    return obj


def parse(text):
    """Every JSON value in text, one after another, with or without whitespace between them."""
    decoder, out, i = json.JSONDecoder(), [], 0
    while True:
        while i < len(text) and text[i].isspace():
            i += 1
        if i == len(text):
            return out
        value, i = decoder.raw_decode(text, i)
        out.append(value)


async def read(paths, errors=False):
    """The payload of every saved reply, in order, across files. errors: return a tool error as a ReplyError instead of raising it."""
    def _text(path):
        if path == "-":
            return sys.stdin.read()
        with open(path) as f:
            return f.read()

    def _payload(raw):
        try:
            return unwrap(raw)
        except ReplyError as e:
            if errors:
                return e
            raise
    texts = await asyncio.gather(*(asyncio.to_thread(_text, p) for p in paths))
    return [_payload(raw) for t in texts for raw in parse(t)]


def note_type_names(payloads):
    """{note type id: name} from anki_note_types_list pages, for search replies from servers that name types only by id."""
    return {t["id"]: t["name"] for p in payloads for t in p.get("items", []) if "note_count" in t}


def notes(payloads, type_names=None):
    """Note rows {"id", "model", "tags", "fields": {name: value}} from anki_notes_summary or anki_notes_search pages, or anki_notes_get.

    A summary (anki_notes_summary, or a search without include_fields) gives only the first field,
    under the name ""; anki_notes_summary rows also carry "media", and their type:: tag as the only tag.
    With include_fields: true a search gives every field and the note type's name.
    """
    type_names = type_names or {}
    out = []
    for p in payloads:
        if "items" in p:  # anki_notes_search
            for n in p["items"]:
                if "media" in n and "first_field" in n:  # anki_notes_summary
                    out.append({"id": n["id"], "model": n.get("note_type", ""), "tags": [n["type"]] if n.get("type") else [],
                                "fields": {"": n["first_field"]}, "media": n["media"]})
                elif isinstance(n.get("fields"), list):  # include_fields: true, each item as anki_notes_get returns it
                    out.append({"id": n["id"], "model": n.get("note_type_name", ""), "tags": n.get("tags", []),
                                "fields": {f["name"]: f["value"] for f in n["fields"]}})
                elif "note_type_id" in n:  # a summary: the first field only; servers before 47c5699 name the type only by id
                    out.append({"id": n["id"], "model": n.get("note_type_name") or type_names.get(n["note_type_id"], ""), "tags": n.get("tags", []),
                                "fields": {"": n.get("first_field", "")}})
        elif "note_type_id" in p:  # anki_notes_get
            out.append({"id": p["id"], "model": p.get("note_type_name", ""), "tags": p.get("tags", []),
                        "fields": {f["name"]: f["value"] for f in p.get("fields", [])}})
    return out


def first_field(note):
    return next(iter(note["fields"].values()), "")


def decks(payloads):
    """{deck name: id} from anki_decks_list pages."""
    return {d["name"]: d["id"] for p in payloads for d in p.get("items", [])}


def description(payload):
    """(deck name, description) from anki_decks_get."""
    return payload.get("name", ""), payload.get("description") or ""


def templates(payload):
    """{card name: {"Front", "Back"}} from anki_note_types_get."""
    return {x["name"]: {"Front": x["question_format"], "Back": x["answer_format"]} for x in payload["templates"]}


def call(tool, **args):
    return {"tool": tool, "args": args}
