# Does the next-role ranking survive comparing nearby calls once each?

2 January 2027 · @weals-theater with OpenAI Codex · exploratory T-5595 audit

[The strict score in #5595](../../theories/current/next-caller-form.md)
by @rashevskiivv compares each role change to every repeat within a local
group. [#5834](https://github.com/DenisSergeevitch/whales2human/pull/5834)
found 4,228 pairs with both successors in the future.
[#5842](https://github.com/DenisSergeevitch/whales2human/pull/5842)
matched two bits of preceding history. Those outcomes are known. Another
possibility is drift through the exchange. A distinctive call late in a
run can win against many earlier calls and lose to its nearest alternative.
I will compare **all minimum-time assignments without replacement** with
their random counterparts at exactly the same number of comparisons per
group. See the [rhythm guide](../../theories/current/shared-rhythm.md).
This measures the stability of a published ranking on reused data.
It cannot establish that whales pass turns.
## Reconstruct one fixed score

Use [#5595's strict program](../next-caller-form/score.py) from
`7c3fa798c083ac31a72abbe86505265e0ee5d7d3`, its four exact SHA-256 pins
and [duplicate tool](../../tools/coda_pairs.py) with its CSV. Credit
[Sharma, Gero and colleagues, Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues)
for S01 dialogues, rhythms and ornaments at 7228c8e and
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) for S19A
retag.csv at aab40e2. Read numeric flags by opcode only. No raw tables
or flags redistributed. The question originates with
[Lachevre](../../SOURCES.md#s5595l-lachevre-2026-on-the-timing-of-codas).

All 3,840 S01 rows, ordered by REC, TsTo then source line. Keep the
immediate neighbors in this order within REC even if excluded as index
calls. For each call get Bout from S19A within strictly .060 s on the
same tag, subtracting 7446.3355 s from sw133a before lookup. Prefer
matching Whale then nearest time then file order. If none, inherit from
the closest assigned S01 time in REC, including prior fills, then lowest
line, else 'only'. Local group = REC, Bout, Whale. Do not use inferred
identity, IPIs, tag motion or counts from the retagging. S19A can join
calls. Role numbers restart and sw061b can conflate voices. Shared clicks,
missing entries and echoes remain possible. No inference about silence,
arrival, real-time availability of labels or an individual recipient.

Use every index with a successor in REC except the second views per
tools/coda-pairs.csv (discard its click_twice line if set, otherwise
larger line for each dialogues pair), dialogue lines 110,471,556,1085,
1408,1671,1672,1685,2641,2744,3219,3514,52,129 and sw106a after 30625 s.
Fit to all those indices, including overlaps, as in the parent.
Outcome = next mark has a different Whale. Use the parent's timing without R
features, Duration, nClicks, mean gap, nClicks/Duration, first two gap
shares summed, population CV of shares, first/last ratio, ornament flag
and 28 gap shares padded with zero, using first nClicks−1 gaps. Use the
pinned program for undefined ratios. Training medians replace missing
values, center and divide by training population SD (use 1 below 1e−12).
Five GroupKFold folds by the parent's day strings, no shuffle, balanced
logistic liblinear C=1 L2 seed 0 max_iter 1000, held-out decision score.
Group all related views by launch date as in the [recording rules](../README.md#which-recordings-count)
(2014 Apr 16/24/29, 2015 Mar 2/19/26/31 and Apr 1/7/10, 2016 Apr 24
and May 12/13). No reserved or independent encounters.

## Pairing without replacement

* Require the strict within-group AUC within .0001 of .53724. Keep for
  evaluation only indices whose immediate successor starts strictly
  after the printed end (binary64 TsTo + Duration) in the same REC.
  Reproduce the 4,228 pairs or explain any difference before interpreting.
  In a stricter check require also a matching successor Bout and a successor
  passing the same clean index screens (it need not have a successor).
* Within REC × Bout × Whale, pair one change and one repeat. Maximize
  number of pairs (= smaller class count), each **index** used once.
  Minimize the sum of absolute onset differences in integer microseconds
  (round to nearest, even ties). Among all cost ties find the smallest
  and largest total rank credit, 1 when the change scores higher, 0
  lower, ½ equal. Use a rectangular assignment with cost multiplied by
  2 × group pair count + 1 before adding or subtracting double credit.
  Independently check the primary minimum time by ordered sequence
  matching and credit bounds by direct enumeration for small groups.
  Test two changes against two repeats where both assignments have
  equal time but unequal credit, and another with a unique best pairing.
* Weight each matched pair once. Compare to the exact mean under uniform
  maximum-cardinality pairings without time preference. That is each
  group's all-pairs AUC weighted by its matched count. Also show the
  parent's all-pairs AUC weighted by changes × repeats / eligible indices
  in group, and mean time separations. Report calls, groups and matched
  pairs by date, losses and wins by line when available. Relating calls
  to nearby controls can condition on the outcome, so this is a
  retrospective stress test. Distinct indices can still share successors
  as inputs and ambient conditions.
* Predict a majority of correct ranks even at the least favorable
  minimum, both overall and refitting and rematching after removing
  each date in turn. Fail the robust majority if any maximum is at or
  below half, otherwise unresolved if ties cross half or fewer than
  two dates contribute. Report the whole deletion range, not an
  independent-pair probability. No discovery check on reused dates.

Run from the repository root with the four files named in the
[parent plan](../next-caller-form/plan.md) in DATA and Python 3.12 with
NumPy, SciPy and scikit-learn.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/nearest-turn/analysis.py DATA
```
