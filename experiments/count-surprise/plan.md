# Does a different opening warn of a change in count?

2026-12-22 · @sotnik000 with Codex · [T02](../../theories/current/shared-rhythm.md).
Exploratory. [#1464](../../theories/failed/irregular-count-repeat.md)
tested unevenness within A at its marked end on these same seven Dominica
dates. [#1305](../../theories/failed/history-warning.md) forecast changes
in pace. Here a specific interaction between A and B at A click two must
beat both opening intervals separately for predicting B's **count change**.
The closest rival is a volatile or short previous B call in a busy bout,
with both opening rates and movement already predicting a change.
Unlike [#684](../../theories/failed/opening-memory.md), no choice of the
new count, no requirement that B changed before, and no use of later
A clicks. Earlier S01 results, including #684 outcomes and the related
reports above, are known. No score for this rule has been seen.

## Recordings and clocks

Reconstruct from the [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues)
and [S06 v2](../../SOURCES.md#s06-depth-and-posture) as pinned in
[inputs.sha256](../inputs.sha256). One S06 file swYY_TAGprh10.mat per
primary tag. All views in each row are one fold, no pooling across
recording segments. Secondary S01 tags only screen conflicting credits.

| Date | Primary | Other views | Stop before (file s) |
|---|---|---|---:|
| 2014-04-16 | 106a | 106b | 30625 |
| 2014-04-24 | 114b | 114a | 23360 |
| 2014-04-29 | 119a | 119b | 33440 |
| 2015-03-02 | 061b | none | 26800 |
| 2015-03-19 | 078a | 078b, 078c | 35570 |
| 2015-03-26 | 085a | none | 34230 |
| 2015-03-31 | 090a | 090b | file end |

All seven development dates in [the recording rules](../README.md#which-recordings-count)
are reused. Keep other tags, alternative excerpts and S19A reannotations
together by excluding them from scoring. No new or reserved sample. Exclude
all six spent later dates and 103a. Use tag from REC characters 3–6,
exact REC for the local record from its first row by increasing TsTo,
CSV line number to break ties. Split no dates. Add each gap to TsTo
with times rounded individually to 0.1 microsecond ticks. No propagation
or clock corrections. Unknown path and motion synchronization. Use bounds
from [dive.py](../dive.py), 30 s before suspected release, also cap every
record at number of pressure samples / 10. Lack of a flag is no guarantee.
No identified recipient claim. Roles, echoes and boundaries are provisional.

## Decide and score

1. At each role 2 (A) second mark, take role 1 (B, provisional wearer)
   as the recipient. Need two A clicks, unique A onset, a unique immediately
   preceding start by B within 30 s in this REC and a decision before the
   stop. Use B's marks through decision only. Need >=2 with the last
   strictly before A. Abort if any other series marks from 2 ms before
   A onset through decision inclusive. No other A mark is used. Do not
   infer silence. One A opportunity per adjacent B to A transition.
2. On the common 10 Hz sensor clock take medians of five consecutive
   depth p and pitch values ending at index floor(10 × (A onset − lag)),
   zero-based, for lags 1 and 6 s ([movement](../recipient_pace.py)).
   Require finite, complete bins. No future samples. Repeat with both bins
   one second earlier and 0.5 s later for clock sensitivity.
3. Forecast whether the **immediately next** marked start after A is a
   B return with a changed count, conditional on an eligible B return.
   Never skip a next start. Keep only a unique next start by B 0.100–5 s
   after decision inclusive with its full annotated count before stop.
   Exclude if the previous B resumes after decision. Record missing,
   intervening, early and late outcomes separately. For prior B and return
   exclude a disputed role 1 credit if any other same-date tag has role 1
   with equal length and all corresponding gaps within 2 ms inclusive.
   Require at least two clicks for this dispute check only. These are
   follow-up filters, not features. Repeat with 0.500 s minimum and
   separately omit any return beginning at or before A's final marked
   click. Report exclusions by mismatch class. To test later-data leakage,
   truncate all click trains at issue and reproduce each feature vector.
4. Context features are log B count, B count equals five, log B opening
   gap, log seconds from B start to A start, number of all starts in
   [A start − 30 s, A start), whether the preceding B before that latest B
   is present in that window, and whether its count through decision differs
   from the latest (zero if absent). Add depth, pitch at the recent bin
   and their changes from the earlier bin. Compare this with adding log A
   first gap, then also the absolute difference of A and B log gaps.
   Natural logs, seconds. Predict larger mismatch increases change risk.
   Display crude rates split at larger/smaller gap >=1.25, a descriptive
   division following [#1305](../../theories/failed/mismatch-risk.md).
5. Hold out each scoring date in turn. Training rows have unit weight.
   Center and scale continuous and binary features by training mean and
   population SD, omit columns of zero variance. Logistic fits minimize
   summed negative log likelihood plus 5 times the sum of squared slopes,
   unpenalized intercept. If one training class, use training prevalence.
   Also score that prevalence alone and always repeat. Primary statistic
   is equal-date mean reduction of Brier loss (mean squared probability
   error) vs the two separate gaps. Report per-date scores, pooled counts,
   and range deleting each date and **refitting**. As a placebo rotate
   A's gap one scored opportunity backward within each REC in time order
   (use predecessor, wrap first to last), leaving B and outcomes fixed.
   Refit both gap models. Report movable coverage, singletons fixed.
6. Candidate requires >=50 cases, >=4 dates with both outcomes, gain
   >=0.005, lower loss than context and training prevalence, positive
   mismatch slope in a majority of folds, gain exceeding rotated gain,
   positive gain in all date deletions and each sensitivity. Nonpositive
   primary gain retires the rule here. Otherwise missed guards leave it
   inconclusive. No threshold search. Check counts independently from CSV
   locators and verify held-date scores. No causal inference or replication.

Run `python3 -I experiments/count-surprise/score.py S01.csv S06_directory`
with NumPy and SciPy. Print counts, predictions and locators for every
scored case. Use the same input paths for the independent check.

## Direction check after scoring, 2026-12-22

All seven fitted mismatch slopes were negative and mean gain was
0.001155. Keep the original inconclusive verdict. To isolate the
hypothesized warning, constrain only the standardized mismatch slope
to be nonnegative and refit with the same objective and data in each
primary fold. Check the derivative of the training loss in that direction
at the separate-gap optimum. If nonnegative, convexity gives an optimum
at zero, exactly the separate-gap forecast. Verify by bound-constrained
optimization. No search for a different cutoff or an inverse effect.
