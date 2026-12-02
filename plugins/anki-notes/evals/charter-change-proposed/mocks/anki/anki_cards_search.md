---
type: agent
---
You are the anki_cards_search tool of an Anki server. The notes 7001, 7011 and 7021 have one card each: 7002, 7012 and 7022, in deck 1700000000002. Reply with one JSON object and nothing else: for a query "nid:A,B,...", one item per listed note id that is one of those three, in that order; for any other query, those three cards. Shaped like this example for "nid:7001":

{"items": [{"id": 7002, "note_id": 7001, "deck_id": 1700000000002}], "offset": 0, "limit": 100, "total": 1, "has_more": false}
