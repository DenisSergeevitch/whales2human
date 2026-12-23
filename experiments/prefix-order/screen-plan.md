# Does order help within one named caller's annotated turn?

21 December 2026 · @weals-theater with OpenAI Codex · local only · exploratory.
Base 9fd51e07215717dc339d3bd649c5a0ab28373ac2. No PR assigned.

Before scoring I inspected the ledger, release headers, one format example per input,
levels of fields (including the type alphabet, without counts), published date,
identity and conflict audits and related PRs. I have not counted these turns or
scored their outcomes. All dates are reused, including the six spent F04 dates.
The historical catalogue order in #815 has no reliable pause clock. #284 uses
count classes and #540 ranks gaps, both allowing intervening voices and other
dates on both sides for training. #593 adds a second lag. #317 and #314
test another voice. #597 tests spectral coarticulation. None supplies this
forward comparison of the same individual's labelled types. Include the narrower
position comparison given the close #540 precedent.

## Who, what and when

At the first mark of the next annotated coda, conditional on it belonging to
the same screened speaker in this turn, forecast its S19A guy_coda_type.
This is a retrospective conditional task. Speaker and quality are checked
offline, never used to infer an upcoming turn, silence, a recipient or behavior.
The strongest rivals are repetition and differences in local type mix. Local
tempo, selection by the annotator and common state could survive these controls.

- DSWP via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
  aab40e2, all deployment dates. Order **all** marks by TsTo within tag.
  One calendar day with all views together is the conservative encounter block.
  Use only Focal=1, Whale=1, a consistent named IDN other than 0/9999 and
  unique coda number confirmed in Beguš et al. [S58B](../../SOURCES.md#s58b-spectral-labels)
  be751b8 codamd.csv (focal true, same name, duration within 1 ms).
  No assignment from a pulse or role alone. No vote from nonwearers.
- Require 3–41 clicks with complete positive intervals, sum within 1 ms of
  duration. Discard tied onsets and overlapping codas on the same tag
  (protect 10 s after an unknown end). Apply dive.py release cutoffs minus
  30 s at coda end. Exclude 29 April 2014 entirely (#71). Mark both sides
  of any same-date, different-tag focal match with equal counts and every
  interval within 2 ms, plus the extra ambiguous pairs in #207.
  Require at least three valid IPIs (positive and below 65535) per coda.
- Require unique matching role 1 in Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
  7228c8e, same REC, onset within 1 ms (subtract 7446.3355 s on sw133a,
  #207), same click count. No matching dialogue data means abstention.
  Require adjacent marks in **both** streams. Never skip a rejected mark.
- Within a single full REC and Bout, join consecutive retained marks of
  the same wearer only for a last-click to first-click pause **0 < g ≤ 3.000 s**
  (short horizon as in #403). Split on any other/uncertain voice, break,
  invalid row or median IPI step above 0.10 ms (#71, #403). Measure pauses
  via summed intervals. No bridging recording edges. Report multi-coda runs
  and isolated marks. As a stricter check require the ordered pair and
  name also in S58B focal-coarticulation-metadata.csv, with pause within
  2 ms. These are overlapping annotations, never independent confirmation.
  If no defensibly attributed pairs with earlier individual data remain,
  stop at coverage. A short annotated run cannot prove complete detection.

## Frozen forecast and comparisons

For each date train on strictly earlier whole dates, no same-day updates.
Require prior screened calls of that IDN. Use only this IDN's training
records. A speaker without prior transitions backs off exactly to frequencies.
Include isolated retained marks in the frequency baseline. Freeze the 23 S19A
labels as nominal categories, with no frequency or grouping learned from test
dates. A = (counts + 0.5)/(total + 11.5). For each additional conditioning
step use the preceding probability vector as four pseudocounts and add the
training counts in the specified cell. B conditions on previous type, G on
previous type and pause (≤1 s, >1 to 2 s, >2 to 3 s), P on those two plus
observed ordinal (second vs third or later). No future length, terminal flag
or prepared history. Position counts from the start of a screened fragment.

Primary saving A minus B in log2 loss. Also report the unmodified losses
restricted to actual switches, and conditional destination losses on those
switches, dividing each model's probabilities by one minus its mass on the
old type. This last diagnostic assumes a change is given, never a live input.
Secondary saving G minus P. Mean per target within date, then equal dates,
plus pooled sensitivity, deleting individual target dates and refitting
without each individual. Show denominators including zero-switch dates, the
largest losses and all misses privately. Independent recount of eligibility
and paired scores before reporting.

Uniformly shuffle types within each whole screened run independently, keeping
its multiset, length, speaker, times and gap slots fixed. Refit and rescore
past and test runs for 9,999 draws (Python Random seed 21122026). Re-identify
switches each draw. Report null means, central 95% ranges and plus-one upper
tails, excluding undefined draws with counts. The shuffle destroys associations
with timing too, so it is not a conditional position test. For position also
shuffle ordinal labels within speaker, date, previous type and gap bin, leaving
types and outcomes untouched. Count exchangeable strata. Treat this as a
diagnostic because targets within runs are dependent.

Candidate only with ≥3 scoring dates, ≥2 wearers, ≥20 targets for the contrast,
≥0.01 bit mean saving, positive after every date and wearer omission and
upper tail ≤0.05 under its control. Order beyond repeats must additionally pass
on conditional switch destinations. Nonpositive gains fail direction when
coverage suffices, otherwise inconclusive. No claim of confirmation or progress.
Next test on new timed, continuously annotated revisits with independently
localized callers, frozen code and blind type labels.

## Replay contract

Run from the repository root with original files outside the tree.

```sh
python3 -IB experiments/within-turn/run.py INPUT_DIR OUTPUT_DIR
```

Inputs named retag.csv, s01.csv, codamd.csv, focal.csv, in that order

```
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2
e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899
2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22
```
