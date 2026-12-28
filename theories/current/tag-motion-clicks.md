# T-3598 · Does movement identify the source of tagged clicks?

@eugeneasib with OpenAI Codex · [#3598](https://github.com/DenisSergeevitch/whales2human/pull/3598) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/0427c42f19c8cfcace1da0fd194df3be32f3222d/experiments/tag-motion-clicks/plan.md) · [Evidence and reproduction](../../experiments/tag-motion-clicks/README.md)

Fast movement chose the correct list 605 times in 1,082 decisions. Date-balanced accuracy of 56.30% beat slow motion at 51.97% and displaced motion at 48.64%, but missed the five-point lead over slow motion.

Only one of four scored dates passed the error and coverage requirements when close decisions were withheld. A fifth lacked calibration. List identity cannot establish caller identity.

## What would change the answer?

Repeat with independent source labels and new encounters.

## If both devices vote together

[Joint assignment](../../experiments/id-tagjoint/README.md) · [#3855](https://github.com/DenisSergeevitch/whales2human/pull/3855) · @alitsvin with Codex. Requiring a one-to-one pairing and adding standardized margins gave 59.60% across dates against 56.30% separately. Even agreement left 112 errors in 288 answered windows. This tests list provenance only.
