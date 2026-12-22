# Plan: how strong a coda reply would a date-held-out forecast detect?

Written before running the scorer in this branch. Status: **exploratory
diagnostic**. A pilot with the same forecast on the same table is described
under [Data already examined](#data-already-examined). This measures a
test design. It makes no claim about what whales do.

Owner @gulldan. Agent: Claude (plan, scorer and records).
Related: [F05 sensitivity](listener-sensitivity.md) ([#140](https://github.com/DenisSergeevitch/whales2human/pull/140))
did this for a rare descent on four dates. The [positive control](positive-control-plan.md)
([#89](https://github.com/DenisSergeevitch/whales2human/pull/89)) could score
one exposure. Nothing yet says what a coda-timing forecast on the launch
dates could detect.

## Question

Many tracks ask whether one whale's coda improves a forecast of another
whale's next coda beyond the listener's own history, with dates held out.
Most lose. A loss is informative only if the design would have found a
real reply. So plant a reply of known strength in the real time lines and
count how often each decision rule finds it.

Two readings of the repository's losses predict different outcomes.

- **Bounded.** A responder that answers one in five partner codas is found
  nearly always. Then the losses bound replies at about that size.
- **Blind.** Such a responder is usually missed. Then the losses say
  little about replies of that size, and the rule that misses it should
  not be used for the verdict.

## Material

[S01](../SOURCES.md#s01-dominica-dialogues) dialogue table: `REC`, `Whale`,
`TsTo`, `Duration`. One tag per date: the seven development tags (106a,
114b, 119b, 061b, 078a, 085a, 090b) and, for the six later dates, the tag
with the most rows (091b, 097a, 100b, 115b, 133b, 134a). The later dates
are spent for claims. Here they only supply realistic time lines.

A **pair** is a recording with at least two local `Whale` labels of 5 or
more codas. A is the label with more codas, B the next. Labels are local
and unverified. That does not matter for a planted effect.

## Forecast

Grid of 1 s from the listener's first coda to the last coda of the pair.
Target: the listener starts a coda in the next 2 s. Each label of a pair is
a listener in turn.

- **Own history.** Time since the listener's last start and its last
  start-to-start interval, each one-hot in bins with edges 0, 1, 2, 3, 5,
  8, 13, 21, 34 s and a missing bin, and its starts in the last 30 s
  (capped at 10, divided by 10).
- **Cue.** Time since the partner's last start in the same bins, whether a
  partner coda is sounding, and four 0.5 s bins for a partner start in the
  last 2 s.
- **Model.** Logistic regression, L2 penalty 1.0, intercept unpenalised,
  fitted on training dates only.
- **Gain.** Held-out log loss of own history minus log loss with the cue,
  in nats per grid row, for each date in turn.

## Planted reply

1. **Break the link.** Rotate B's time line within the recording by a
   uniform offset that is at least 30 s from either end of the span (for
   spans under 90 s, between a quarter and three quarters of the span).
   This is the repository's usual role-preserving rotation.
2. **Plant.** For a share `p` of A's codas chosen at random, move B's
   nearest unmoved coda to A's start plus a uniform 0.3–2.0 s. B keeps its
   number of codas and durations. Report the realised share.
3. `p` = 0, 0.1, 0.2, 0.3, 0.5. A never replies to B, so half of the
   listener rows carry no effect, as when one of two animals leads.

## Decision rules compared

Thresholds come from 200 rotated corpora with nothing planted. Detection
rates come from 200 fresh corpora per `p`, including `p` = 0.

- **R1, date t-test.** Mean of the date gains above zero with one-sided
  t-test p ≤ 0.05.
- **R2, date mean against rotations.** Mean of the date gains above the
  95th percentile of the unplanted corpora.
- **R3, pooled against rotations.** Row-weighted gain above its 95th
  percentile in the unplanted corpora.

Run on all 13 dates and on the 7 development dates, which is the usual
design here. Seed 140.

## Reading the result

- False detections at `p` = 0 should be near 5% for every rule. A rule
  above 10% is not valid and its detections do not count.
- For each rule and date set, report the smallest tested `p` detected in at
  least 80% of corpora, or "none".
- **Bounded** if every valid rule reaches 80% at `p` ≤ 0.2 on 7 dates.
  **Blind** if no valid rule reaches 80% at `p` ≤ 0.2 on 7 dates. Otherwise
  report which rule separates them.
- Also report where the real S01 gain falls among the 200 unplanted
  corpora for R2 and R3. This is an exploratory by-product on reused
  dates. A high rank would mean some timing between labels, which overlap
  already shows ([T-129](../theories/current/role-free.md)). It would not
  show a reply.

## Limits

One forecast shape, one horizon, one planted mechanism. Other scorers in
the repository use other targets and abstention rules, and each would need
its own planting. A rotation removes fine timing and keeps slow shared
changes only partly. Planting moves real codas, so B's own rhythm is
slightly disturbed, which favours own history and makes detection
harder than adding codas would.

## Data already examined

Pilot before this plan, all 22 tags, 77 pairs, scikit-learn, 30 corpora
per `p`: R1 found 3%, 0%, 7%, 20% and 10% at `p` = 0 to 0.5. R3 found 7%,
0%, 0%, 17% and 100%. R2 was not computed. The real pooled gain was 0.0025
nats (0.85% of the own-history loss) and exceeded 29 of 30 unplanted
corpora. The date t-test on the real data gave p = 0.41. Changes here: one
tag per date, more corpora, separate corpora for thresholds, R2 added, the
7-date design added, a plain NumPy fit.

## Command

```sh
python3 -I experiments/reply_sensitivity.py "$D/S01/sperm-whale-dialogues.csv"
```

Needs NumPy. The script checks the SHA-256 before reading.

## Changes after review

Added 2026-12-21 after the first result and the reviews of [#476](https://github.com/DenisSergeevitch/whales2human/pull/476). The text above is unchanged.

- Step 2 of the planted reply does not say in what order A's chosen codas are taken. The scorer took them in time order, which packs a short B after A's first codas. It now takes them in random order.
- Step 1 rotates within the span of the recording. The span now ends with the last coda and not at its start, so that B's first and last starts cannot wrap onto one time.
- Post hoc additions: gains by held-out date, the same tables without the date that holds most rows, and the Monte Carlo error of a rate.

Rules, thresholds, shares, seed and the reading are as planned. Both versions of the result are on the [result page](reply-sensitivity.md#changes-after-review).
