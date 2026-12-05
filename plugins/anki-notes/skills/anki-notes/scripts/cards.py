# pyright: basic
"""Check a batch of drafted cards against the deck in one step, then print the add call.

Usage: python3 -I cards.py check <cards.json> <deck-pages.json|-> [--prefix aie] [--skip yes-no,...] [--target 0.85]

cards.json is a JSON list of cards, numbered from 1 ("#3"):
  {"deck": "AI Engineering", "stage": "01 Basics", "model": "Basic", "fields": {...}, "tags": [...], "first": true?}

deck-pages.json holds every page of anki_notes_summary for the subject deck,
one reply after another in one file ("-" reads them from stdin). check prints, in order:
  mix      the deck's most common card format and whether it is over the target
  lint     each card's findings (lint_cards.py); errors block the add
  matches  per draft, the deck's notes and earlier drafts worded most like it
           (find_dupes.py); 1.00 is the same first field, which the server
           reports as a duplicate
  call     when nothing blocks: the anki_notes_create_and_queue call(s) to make,
           as JSON, one per 50 cards. The server resolves the deck and note
           type names, skips duplicates, queues "first" cards and syncs.
Exit 1 on any lint error or card without a stage.
"""
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # -I leaves this dir off sys.path
from find_dupes import close_matches  # noqa: E402
from format_mix import mix  # noqa: E402
from lint_cards import lint, read_cards, read_extra, text  # noqa: E402
from replies import ReplyError, call, first_field, note_type_names, notes, read  # noqa: E402

_BATCH = 50  # anki-notes-mcp-server's default ANKI_MAX_BATCH_SIZE


def add_calls(cards):
    """The anki_notes_create_and_queue calls for [(number, card)], in batch order."""
    rows = [dict({"deck": f"{c['deck']}::{c['stage']}", "note_type": c["model"], "fields": c["fields"], "tags": c.get("tags", [])},
                 **({"first": True} if c.get("first") else {})) for _, c in cards]
    return [call("anki_notes_create_and_queue", notes=rows[i:i + _BATCH]) for i in range(0, len(rows), _BATCH)]


def check(cards, deck, prefix=None, skip=(), target=0.85, extra=None):
    """(report lines, blocked) for [(number, card)] against the deck's note rows; extra is lint_cards.read_extra()'s."""
    out, blocked = [], False
    if deck:
        top, share = mix(deck)[0]
        out.append(f"mix: {len(deck)} notes; most common is {top} at {share:.0%}, "
                   f"{'over' if share > target else 'within'} the {target:.0%} target")
    else:
        out.append("mix: the deck has no notes yet")
    existing = [(n["id"], first_field(n)) for n in deck]
    earlier = []
    for n, c in cards:
        draft = next(iter(c.get("fields", {}).values()), "")
        out.append(f"#{n} {text(draft)[:70]}")
        findings = lint(c, prefix, skip, extra) + ([] if c.get("stage") else [("error", "stage: no stage chosen")])
        for sev, msg in findings:
            out.append(f"    [{sev}] {msg}")
            blocked = blocked or sev == "error"
        for s, nid, f in close_matches(draft, existing + earlier):
            out.append(f"    {s:.2f} {nid if isinstance(nid, str) else f'note {nid}'}: {text(f)[:90]}")
        earlier.append((f"draft #{n}", draft))
    return out, blocked


def _flag(args, name, default=None):
    return args[args.index(name) + 1] if name in args else default


async def main():
    args = sys.argv[1:]
    if len(args) < 3 or args[0] != "check":
        sys.exit(__doc__)
    skip = _flag(args, "--skip", "").split(",") if "--skip" in args else ()
    try:
        cards, pages, extra = await asyncio.gather(read_cards(args[1]), read([args[2]]), read_extra())
        deck = notes(pages, note_type_names(pages))
    except ReplyError as e:
        sys.exit(f"a saved reply is an error: {e}")
    lines, blocked = check(cards, deck, _flag(args, "--prefix"), skip, float(_flag(args, "--target", 0.85)), extra)
    print("\n".join(lines))
    if blocked:
        sys.exit("fix the errors above, then check again")
    print(json.dumps(add_calls(cards)))


if __name__ == "__main__":
    asyncio.run(main())
