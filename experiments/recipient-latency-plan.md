# NEW · Does a fast opening shorten the recipient's next start?

**Status: retrospective, exploratory.** I have read the launch findings, current and failed theories, open PRs (including #40, #47 and #61), and the S01 schema. I have not scored this rule's outcomes. The S01 release is linked, not bundled; its SHA-256 is `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.

## Question and predictions

Does a role-1 whale's fast five-click coda predict a **different role's next recorded start** sooner than the recipient's own recent calling pace predicts? A coda is a short click train; a role is the source's local label, not a proven individual identity.

- **Acoustic distinction:** exactly five clicks, with four positive inter-click intervals (ICIs). `fast` means the first-to-fifth click span is below 0.5 s; otherwise it is slow.
- **Cue time (not a real-time forecast):** the fifth click of the role-1 coda. The recipient must not have started a different-role call since the cue began. The analysis is retrospective: the observed 10-s return selects the recipient role, and latest-cue deduplication also uses that return.
- **Caller and recipient:** role 1 is the putative tag wearer/caller; the first different role after that click is the recipient. Role labels can pool animals and can misassign sources.
- **Behavior and horizon:** latency from the fifth click to the recipient's next recorded start. A return must be observed within 10 s; no return is an abstention, not evidence of silence. The secondary binary outcome is a start within 2 s.
- **Unit:** one recipient start. If several eligible cues lead to the same observed start, retrospectively retain only the latest cue, chosen by time rather than outcome. One tag per date is used to avoid counting simultaneous views as independent encounters.
- **Expected direction:** fast cues have shorter latency than slow cues after accounting for the recipient's history.

## Eligibility and history

Use the seven development dates in `experiments/closing.py`, and only these one-tag-per-date views: `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, and `sw090a`. Keep every view of an encounter together; do not use the six later S01 dates as a new holdout.

For each candidate, require:

1. A role-1 row with exactly five clicks and four positive ICIs in the selected recording.
2. No different-role row already underway at the cue onset or fifth click.
3. A later different-role row within 10 s of the fifth click. If none exists, abstain.
4. At least two earlier rows for that recipient role in the same recording, with the latest earlier call finished before cue onset. The baseline history is the most recent same-role inter-start interval. Activity is the number of that role's starts in the 10 s before the fifth click.

Report all cue counts, abstentions, exclusions, unique scored starts, fast/slow counts and misses by date. Multiple cues or overlapping roles are not independent whales.

## Score and comparison

The primary response is natural-log latency. Fit ordinary least squares on training dates only (a retrospective held-out comparison, not a real-time forecast):

- baseline: intercept + log(history) + activity;
- acoustic: the same terms + `fast`.

Use leave-one-date-out retrospective prediction for each of the seven dates. The primary score is the equal-date mean squared error of predicted log latency; lower is better. A useful acoustic gain is at least 0.01 log² (about 10% RMS latency), with a negative acoustic `fast` coefficient. Report each date's gain, the largest-date deletion, and a date-sign-flip uncertainty check. Also report the 2-second count and latency misses. A miss is an absolute log-latency error greater than ln 2 (a factor-of-two error); list its cue and recipient source row numbers.

**Comparison/control:** rotate `fast` labels within recording and recipient-role strata, preserving history, activity, outcomes and the number of fast cues. Repeat 2,000 times with seed zero and compare the pooled acoustic coefficient with this null. This breaks the proposed cue link without changing the recipient's own history or shared recording.

## Failure and limits

The simple prediction is not supported if held-out gain is below 0.01 log², the acoustic coefficient is not negative, or the result is driven by one date. An underpowered or unstable result is inconclusive, not a positive discovery. This is an exploratory reanalysis of already examined development encounters, not biological replication. It cannot establish hearing, intention, movement, or a dive command; partial annotations, echoes, local roles and shared schedules remain limitations. The next decisive test needs new synchronized, independently identified caller and recipient records with continuous coverage.

Related PRs test other cues or outcomes. This plan differs in its unique-recipient-start unit, continuous latency outcome, one-tag sample and history/activity comparison; it is not presented as an independent field replication.

## Post-freeze review clarification

The default replay preserves the original 127-start analysis. The optional `--exclude-disputed` check excludes cross-tag duplicate role-1 five-click wearer cues before pairing, using the same conservative same-date/max-gap-difference `< 2 ms` rule as `closing.py`. In the pinned data it flags 41 selected cues, of which only `2261→2262` reaches the candidate set. The result page reports the filtered denominator, gain and uncertainty. No cutoff, outcome or abstention rule was changed.
