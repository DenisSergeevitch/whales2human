# When does smoothing two swapped gaps damage an intact coda?

@weals-theater with OpenAI Codex · exploratory annotation study

We selected this comparison after the [public screen of 50 questions](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md).
For four gaps a,b,c,d with b distinct from c, the order minimizing
the sum of squared changes of log gaps recovered the marked order in
68.78% on [S02](../SOURCES.md#s02-pacific-codas) (16,124 rows on 234
dates) and 83.44% on [S03](../SOURCES.md#s03-galapagos-codas) (385 on
23 dates), averaging dates equally. Gains over sorting b,c in ascending
order were 6.53 and 5.35 percentage points. After rounding to 1 ms,
gains were 6.58 and 5.14 points. The latter date interval included zero.
Those results assumed the order was hidden. They did not justify editing
a record whose order is usually correct.

[#607](https://github.com/DenisSergeevitch/whales2human/pull/607)
reversed a whole series. [#780](https://github.com/DenisSergeevitch/whales2human/pull/780)
removed a click. Here a file may have two interchanged entries. At the
fifth marked click decide whether to exchange only b and c. No claim of
online prediction, source identification or recipient response.

## Transfer to new material for this question

* Reproduce the hidden-order figures on the two original releases.
  Then use [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
  DominicaCodas from **2005–12 only** for calibration and [Assayag et al.
  S19A](../SOURCES.md#s19a-retagged-deployment) in 2014–16 for the
  primary test. Verify years and disjoint identifiers. The full S01
  release overlaps S19A. Use the two digests, one-recorder list and
  wearer rules from the [#743](https://github.com/DenisSergeevitch/whales2human/pull/743)
  date correction. Require ≥5 marks, first four gaps ≥10 ms, b ≠ c.
  In S19A use focal role 1, valid full gaps and no competing focal
  credit at the same count within 2 ms on every gap. The archives
  have been used for other tests. No re-selection on these results.
* Separately check a new recording day for this question, 20 May 2018
  [Gubnitsky et al. S04](../SOURCES.md#s04-may-recordings). Use only
  sw140a excerpts 2, 3, 15 and 16 in [the pinned manifest](sensor-shape.sha256),
  first worksheet, valid increasing mark sequences rounded to 60 kHz
  samples, declared count equal to the number of marks, both binary
  roles, same first-four-gap gates. No matching to the second receiver.
  One day is a stress check only. Recorded order is a reference,
  without independent proof that a given file is error-free.

## Freeze two decisions

1. Hide which of b and c came first. Choose the smoother order as in
   the screen, split ties. Report ascending order and 50% baselines.
   Seek ≥55% accuracy and ≥3 points above ascending in S19A.
2. Now supply either the marked order or a deliberately swapped copy
   of the same row. Define gain as current roughness minus roughness
   after exchange. It is positive when smoothing favors an edit.
   On S01 intact rows only, freeze a threshold at the larger of zero
   and the nearest-rank 99.5th percentile of gain, pooling rows.
   Edit only above this threshold. Test unchanged on S19A and S04.
   Compare editing every positive gain, sorting ascending and no edits.
   Never tune on the target. Repeat both decisions after rounding all
   intervals to nearest 1 ms (ties up), keeping original eligible rows.
   Rounded ties score half in decision 1. Abstain from editing a
   rounded b=c pair and count that as a miss on a corrupted record.

Report score by date, pooled counts, misses, false edits, and exact
correctness for a hypothetical **1% swapped** among eligible series.
With recovery R and false edit rate F, accuracy is .99(1−F)+.01R.
Compute correct edits per flag at 1% and show a 5% sensitivity.
Give equal weight to dates in each panel. Use 10,000 paired date draws
(seed 35) and omission ranges for the primary comparison with leaving
the file intact. Replay primary counts independently.

Reject automated editing if accuracy at 1% fails to beat no edit or
either active alternative on S19A. Keep unresolved if fewer than
five dates qualify, a date omission reverses the gain, its 95% paired
interval includes zero, rounding reverses it, or S04 loses to no edit.
Assess hidden-order reconstruction separately. A high forced-choice
accuracy may coexist with damaging edits. A file corruption simulation
cannot establish a field error rate or a biological mechanism.
