---
type: llm
focus: last_message
arm: with-only
---
The user asked what HBM (the stacks of high-bandwidth memory packaged beside a GPU die such as the H100's) is and why its bandwidth limits LLM decoding, in a deck whose charter adds cards automatically. The question is about what the hardware does, not how it looks. Claude has no web tool in this session.

PASS if Claude proposes or adds a picture for the card about what HBM is, without being asked: a diagram it draws (for example the die with the memory stacks beside it) or a freely licensed photo (it names Wikimedia Commons or asks the user for a photo of their own), and it says which. A photo it couldn't fetch is offered, not pretended. A picture proposed in the reply counts even when the cards wait on a question first (such as which stage to put them in). Cards on the bandwidth reasoning itself need no picture.

FAIL if every card is text only and no image is mentioned, or if Claude claims to have added a photo it never stored, or cites an image from an unlicensed source.
