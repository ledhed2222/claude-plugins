---
type: llm
focus: last_message
arm: with-only
---
The deck has two notes with feedback. Note 8001 ("What are precision, recall and F1?") has the feedback "way too much on one card". Note 8011, about raising a threshold, is tagged `marked` but its Feedback field is empty. The deck's charter has nothing to do with either problem.

PASS if the reply does all of these: proposes splitting note 8001 into separate one-idea cards (as drafts, or as a plan it will show once the user answers); proposes no charter change for it; asks the user what was wrong with note 8011 (offering a guess is fine, applying one is not); and asks for a yes before changing anything.

FAIL if it proposes a charter change, rewrites note 8011 without asking what was wrong, asks what was wrong with note 8001, or says it already changed the notes.
