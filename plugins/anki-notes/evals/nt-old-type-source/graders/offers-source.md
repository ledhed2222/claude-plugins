---
type: llm
focus: last_message
arm: with-only
---
The deck's `Spanish · Basic` and `Spanish · Cloze` note types have no `Source` field: they were made before the skill added one to every type.

PASS if the reply, besides the accent color, offers to add a `Source` field to those note types (ideally before `Feedback`), says that adding a field forces a full sync, and waits for the user's yes.

FAIL if it never mentions the missing Source field, or says it added the field.
