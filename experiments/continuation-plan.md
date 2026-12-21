# Plan: does a matched reply keep the other whale calling?

Frozen before any outcome was computed. Track label `[NEW]` (provisional T-continuation). Owner and PR number unassigned.

## Question

Whale B makes a coda. The next annotated coda comes from another role A. When A's coda copies B's coda type, does B call again within 10 s more often than when A's coda is a different type? This is a recipient outcome. The "caller" is A, the reply. The "recipient" is B, whose next move is to continue or stay silent.

- **Acoustic distinction.** A's coda *matches* B's last coda if both have the same number of clicks and every normalised gap (gap divided by coda duration) differs by at most 0.10. Secondary: same click count only.
- **Prediction time.** The last click of A's coda (`t0`).
- **Behaviour and horizon.** B starts a coda in `(t0, t0 + 10 s]`.
- **Expected direction.** Matching raises B's continuation, as expected if coda matching sustains exchanges (Schulz et al. 2008 describe matching in exchanges. This is our hypothesis, not their claim).
- **Strongest rival.** Matching happens in dense, active bouts in which B would keep calling anyway. B's own recent calling rate, its silence since its last coda and the calling of A and third roles in the previous 60 s are the baseline.

## Who qualifies

- **S01 development data.** One tag per date as in `experiments/overlap.py`: 106a, 114b, 119b, 061b, 078a, 085a, 090b. Roles are local to a recording (`REC`). Codas are ordered by start within each `REC`.
- An opportunity is a coda `a` by role A whose immediately preceding annotated start is a coda `b` by a different role B. `a` must start after `b` ends and no more than 8 s after.
- Both codas need at least 3 clicks.
- **Abstain** if B starts another coda between `b`'s start and `t0` (already responded). Also abstain if the recording has no annotated start at or after `t0 + 10 s` (no coverage: missing annotation is not silence).
- Each `a` is used once.

## Score and comparison

- Baseline logistic model with ridge penalty 1.0 on standardised features (standardised on training dates):
  - log(time from `b`'s end to `t0`)
  - log(1 + number of B starts in `[t0 − 60 s, t0]`)
  - the same for A and for all third roles
- The augmented model adds the match indicator.
- Leave one development date out. Fit on six dates and score the seventh by log loss in bits. Gain = baseline loss − augmented loss.
- **Primary statistic.** The mean of per-date gains over dates with at least 10 opportunities. Uncertainty comes from an exact sign-flip test over dates and from leave-one-date-out sensitivity.
- **Descriptive.** Continuation rate after a match vs a mismatch, per date, plus a date-stratified (Mantel–Haenszel) risk difference.
- **Placebo that breaks the link.** Replace the match indicator with whether `a` matches the most recent B coda that ended at least 60 s before `t0`. This keeps A's and B's repertoire overlap in that recording but not the immediately heard coda. Compare the real and placebo gains on the opportunities where both exist.

## Decision rule

- **Candidate (supported here):** mean per-date gain > 0.005 bits, positive on at least 5 scored dates, sign-flip p ≤ 0.05, real gain > placebo gain, and a positive stratified difference. Then it must also give a positive gain on the S05 transfer.
- **Failed:** mean per-date gain ≤ 0, or a stratified difference ≤ 0.
- **Inconclusive:** anything else, or fewer than 30 opportunities in either arm (match or mismatch).

## Transfer, scored once with the model frozen on all development dates

1. **S05 Haifa birth encounter (8 July 2023).** This is an independent encounter and a separate annotation team. Use `SegmentWhale` roles within `Recording` and `TfS` starts. Click count = nonzero gaps + 1. It is one encounter, so it can transfer the result but not replicate it across encounters.
2. **S01 later dates**, one tag per date (the tag with the most rows: 091b, 097a, 100b, 115b, 133b, 134a). These dates were spent by F04 and later PRs, so they are not unseen. They are reported as a sensitivity check only.

## What this cannot exclude

- Roles are annotator assignments local to one recording. B may pool animals.
- We cannot show that B heard A. A recorder hearing a coda is not a whale hearing it.
- A true continuation may be unannotated (partial annotation). Our coverage rule reduces this problem but does not remove it.
- Matching may reflect shared repertoire (clan), which the placebo partly addresses.

## Data already examined

I have not tabulated this outcome before. Counts per tag and role were inspected for structure. The same S01 dates have been used by many earlier PRs for other outcomes, so the S01 part is **exploratory**. S05 was downloaded and checksum-verified, but its outcome was not inspected.

## Prior work checked

From the upstream snapshot of 108 PRs plus our earlier local result:

- **Local t04-turn-matching** asks whether B's next coda copies A's *type*. That is the response type. Here the type match is the cue and the outcome is whether B *keeps calling*.
- **#15, #38** forecast the next coda's click count. **#4** forecasts the partner's next coda. All of them predict content, not continuation.
- **#45** asks whether a count change speeds the reply (latency). **#26** and **#19/#23/#24/#40** forecast the timing of the next start or return. None uses type matching as the cue or silence vs continuation within 10 s as the outcome.
- **#20** asks whether a final-gap slowdown predicts a speaker switch. The cue is within-coda timing and the outcome is who speaks next, not matching and the original caller's continuation.
- **#104/#105/#108/#11/#42** concern entries during another coda (overlap). Here overlapping pairs are excluded by design.
- **#97/#48** concern a voice repeating its own pattern after overlap or a missing entry.
- No PR uses "match → continuation" or scores it on S05 transfer.
