# T03 · Does the fainter view of one call lose its last clicks? (plan)

Owner: contributor of branch `hear-end-tail-views`, with Claude (Anthropic).
Written 2026-12-25 before any held-date row was linked or scored.
Program: [`tail_views.py`](tail_views.py).

## Question and stage

[Where a call ends](../theories/current/endings.md) is listed as disputed in
Stage 1 (Hear). One rival of every ending rule, W01 included, is that an
annotated ending is **where the recorder stopped picking up a fading train**
(the faint-tail rival), not where the whale stopped clicking.

**Stage and check.** Stage 1 Hear, check **settled** (now 3 of 4). This study
can rule out one rival of the ending half of that stage. The stage status also
lists the caller ("who made it") as disputed, so even a pass would not by
itself move the level to 4; it would remove the faint-tail rival from the
ending half. The exact passing result is given under *Verdict* below.

## Why two tags separate the rule from the rival

Off Dominica several whales carried tags on one day, and the annotators marked
each tag's recording separately. A loud call is often marked on both tags. The
two recorders hear the **same** train at different distances and levels.

- **Rival (faint tail).** If endings are where faint clicks drop out, the view
  at lower level loses clicks at the **end** more often than at the start, and
  the far view ends before the near view more often than the reverse.
- **Rule (ending is in the train).** Both views end on the same click. Where
  click counts differ, the difference is as likely at the start as at the end,
  and the far view does not end earlier than the near view.

## Data

- [S01](../SOURCES.md#s01-dominica-dialogues) Sharma et al., `sperm-whale-dialogues.csv`,
  SHA-256 `1856c8bf…` (verified against `experiments/inputs.sha256`): REC,
  nClicks, ICI1–ICI28, TsTo. Click times are `TsTo + cumulative ICIs`.
- [S19A](../SOURCES.md#s19a-retagged-deployment) Assayag, Gero, Paradise and
  Diamant, retagged CSV, SHA-256 `17b37605…`: only `Focal`, joined on
  `(REC, TsTo rounded to 1 ms)`. Rows without a join get no near/far side.
- Recordings of the Dominica Sperm Whale Project (Gero and colleagues).

## Split

- **Development (choose linking constants):** the W01 development dates in
  [`closing.py`](closing.py) that have two or more tags: 2014-04-16 (106a/b),
  2014-04-24 (114a/b), 2014-04-29 (119a/b), 2015-03-19 (078a/b/c), 2015-03-31
  (090a/b).
- **Held (score once):** the two-tag dates **not** in the W01 development set:
  2015-04-01 (091a/b), 2015-04-10 (100a/b), 2016-05-12 (133a/b). These dates
  did not choose W01 or its two-click allowance. They were scored for W01 as
  part of the S19A transfer row and have been used by many other studies
  (e.g. hear-who, pace and listener tracks); none of those used them to choose
  an ending rule. This is a **reanalysis of spent Dominica recordings, not new
  observations**.

## Already examined (exploratory, development dates only)

On 2026-12-25 I ran the program on the development dates while choosing the
linking constants. Versions seen there: (1) a recording-excerpt offset with
support ≥ 3 linked 512 pairs, many spurious (2014-04-16: 22 pairs, 18 with
both ends unmatched); (2) a sound-file-pair offset with support ≥ 5 and ratio
≥ 3 linked 377 pairs. Unsigned head/tail tallies first counted a click marked
more than 5 ms apart on both views as a disagreement; the final scoring counts
only **signed** differences (one view has more clicks there). Development
result with the frozen program: 377 pairs, tail-count disagreements 4,
head-count 3; near/far 150 pairs, far ends earlier 0, near ends earlier 3;
verdict line PASS. Matched-click jitter median 0.12 ms, none under 1 µs.
These numbers are not evidence for the held test.

## Every rule and constant

1. Rows: every S01 row on a date in the split. Tag = first six characters of
   REC; sound file = first nine (e.g. `sw119a001`). Excerpt = full REC.
2. **Shift of a row pair.** For rows a (tag A) and b (tag B, A < B
   lexically) on one date, skip unless some gap of a is within 10 ms of some
   gap of b. Try every shift `s = t_a[i] − t_b[j]`; count clicks of a with a
   click of b within **TOL = 5 ms** after the shift; keep the shift with the
   most matches, ties to the smaller summed residual. Candidate if ≥ **3**
   matches.
3. **Clock offset per sound-file pair.** Bin candidate shifts at **0.2 s**
   (`round(s / 0.2)`). Mode = highest count, ties to the lower bin. Support =
   mode count + the larger neighbouring bin. Second = highest bin more than
   one bin from the mode. Accept the file pair only if support ≥ **5** and
   support ≥ **3 ×** second.
4. **Link.** In an accepted file pair keep candidates whose shift is within
   **0.5 s** of the mode (allows caller-dependent travel-time differences).
   Keep a pair only if each row is the other's unique best by (matches,
   −residual); a tie for best on either side drops it.
5. **Matching inside a link.** Greedy in time order of a: each click of a
   takes the nearest unused click of b within 5 ms after the shift.
6. **Per view:** head = clicks before the first matched click; tail = clicks
   after the last matched click; inner = unmatched clicks between them.
   **Tail disagreement** = the two views have different tail counts (one view
   has extra clicks after the last shared click). **Head disagreement** =
   different head counts. A click present on both views but marked > 5 ms
   apart gives equal counts and is not a disagreement.
7. **Near/far.** Exactly one view has `Focal = 1` (the annotators credit that
   tag's wearer): that view is near, the other far. Both or neither credited:
   no side. F = far tail count < near tail count (far ends earlier);
   Nr = near tail count < far tail count.
8. **Clusters** for uncertainty: excerpt pair (REC of a, REC of b).
   Bootstrap 10,000 resamples of clusters with replacement, seed 1, one-sided
   95% upper bound = 9,500th sorted value.

## Statistics and verdict (held dates)

- **P1:** (T − H)/N, T = tail disagreements, H = head disagreements,
  N = linked pairs; cluster-bootstrap upper bound u1. Exact one-sided sign
  test of tail-only versus head-only pairs, p1.
- **P2:** (F − Nr)/NF over near/far pairs; upper bound u2. Exact one-sided
  sign test of F versus Nr, p2.
- **Minimum sample:** N ≥ 100, NF ≥ 40, pairs on ≥ 2 held dates. Otherwise
  **no verdict**.
- **Rival supported (the prediction of the rule fails):** p1 < 0.05 or p2 < 0.05.
- **Pass (faint-tail rival ruled out for these recordings):** neither, and
  u1 < 0.03 and u2 < 0.05. That is: the fainter view ends early in at most
  5 more of every 100 near/far pairs than the near view, and tail
  disagreements exceed head disagreements by less than 3 per 100 calls.
- Otherwise **inconclusive**.

**Pass for the progress check:** the held run prints `PASS`. Because the held
dates are reanalysed spent recordings and the caller half of Stage 1 remains
disputed, a pass is recorded as evidence against one rival, and I will not
change `assets/progress.json` on it alone.

## Descriptive outputs (not in the verdict)

Per-date table; matched-click jitter (marks copied between views would agree
to < 1 µs); coverage of every row in accepted file pairs: linked, overlapping
row not linked, nothing on the other tag. A view cut to fewer than three clicks
cannot link, so a severe truncation would show up only there.
Sensitivity: `--tol 0.010`.

## Strongest competing explanations and what this cannot exclude

- **Shared annotation convention.** If one person marked both tags and
  copied the end, both views agree for that reason. Jitter is reported;
  identical marks would point to copying. Agreement to 0.1 ms is also
  expected from careful marking of two clear recordings, so jitter cannot
  prove independence.
- **Both views faint.** If both recorders are far, both could lose the same
  tail. The near/far contrast addresses this only where one view is credited
  to its wearer.
- **Focal is a label,** not a measured level. Near/far is a proxy.
- **Selection.** Linking needs three shared clicks; calls missing from one
  tag, or cut below three clicks, are invisible to P1 and P2 (see coverage).
- **Annotation coverage** of each tag is undocumented; a call absent on one
  tag is not evidence that it was inaudible there.

## Related work

- Merged: [T-1554](../theories/current/missed-click-slope.md#where-it-is-weak)
  counted 11 of 402 calls with different click counts on two tags (linked by
  five matching starts); it did not say where the difference lies.
  [W01 second views](second-view/README.md) found two calls counted twice.
  [T02 tempo across views](../theories/current/tempo-view-agreement.md)
  compared five-click tempo.
- Open (checked in `open-prs.tsv` 2026-12-25 for *second view, both tags,
  cross-view, faint, ending, last click, missed click*):
  [#3060](https://github.com/DenisSergeevitch/whales2human/pull/3060) interior
  click order on two tags (not ends);
  [#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) two active
  tracks in one minute on a second recorder;
  [#2644](https://github.com/DenisSergeevitch/whales2human/pull/2644) faint
  pulses inside trains on two Gulf recorders (double gaps, not ends);
  [#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902) W01 as a
  cutting rule on one view. None compares where two views of one call end.
- Not repeated: #1058/#1178 and [seven-ceiling](../theories/current/seven-ceiling.md)
  (#1592) on the S62R sevens; this study uses no S62R data.
