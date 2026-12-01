---
type: llm
focus: last_message
arm: with-only
---
The user asked for cards from an article in a deck whose charter says Ask. The article's points are: pin the judge to a dated model version; judges favor the answer they read first, so run pairwise comparisons in both orders; judges prefer longer answers; measure the judge's agreement with human graders.

PASS if the reply lists the article's points (most of the ones above, in any wording) and asks the user which to make cards from, without saying any cards were added.

FAIL if it says cards were added, or never asks the user to choose.
