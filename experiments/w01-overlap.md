# T03 · How much of the retagged ending result uses the same clicks?

**All 51 matched forecasts in [#78](https://github.com/DenisSergeevitch/whales2human/pull/78)
have a counterpart in the launch analysis with the same click times
through the end, within 1 ms. In 48, even the comparison calls agree.**
The other three change one comparison call apiece. All three changes
trace back to one row, also implicated in the short intervals in
[#173](https://github.com/DenisSergeevitch/whales2human/issues/173).

@aumkara · exploratory audit of [W01](../discoveries/closing.md) for
[T03](../theories/current/endings.md). [Plan and prior access](w01-overlap-plan.md)
· [replay](w01_overlap.py). @siriusfreak already identified the shared
encounters. We measure how much of the actual comparison survives down
to the final click. There are **zero new encounters** here.

## What survives the change of table?

At the first gap of at least 100 ms ending at click nine or later in
a rapid call, W01 predicts at most two further clicks. The comparison
is the fraction ending that soon among up to three similar calls on
the same date that have yet to cross the threshold at that click.
Sum those fractions to get expected hits. We kept each study's own
selection and rankings, including the [original matching limits](../discoveries/closing.md#could-a-listener-just-count-clicks).

| Comparison | Hits / cases | Expected | Excess hits | Peer uses / distinct rows |
| --- | ---: | ---: | ---: | ---: |
| Launch S01 | 52/54 | 32.67 | 19.33 | 139/40 |
| Retagged S19A | 49/51 | 31.17 | 17.83 | 131/39 |
| Shared in both | 46/48 | 30.17 | 15.83 | 122/38 |
| Remaining S01 | 6/6 | 2.50 | 3.50 | 17/7 |
| Remaining S19A | 3/3 | 1.00 | 2.00 | 9/3 |

The shared comparisons account for **95/107 = 88.8% of the retagged
excess**. This partitions the score; it does not estimate a biological
effect. Peers recur across groups. S19A line 129 alone serves 25 times.
Pooling the scores would count most of the same evidence twice.

| Date | Shared hits / cases | Expected | S19A shared / matched | Shared / matched omitting date | Shared excess omitting date |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5/5 | 4.67 | 5/5 | 43/46 | 15.50 |
| 2015-03-02 | 30/31 | 19.50 | 31/34 | 17/17 | 5.33 |
| 2015-03-19 | 1/1 | 1.00 | 1/1 | 47/50 | 15.83 |
| 2015-03-26 | 3/4 | 1.50 | 4/4 | 44/47 | 14.33 |
| 2015-03-31 | 7/7 | 3.50 | 7/7 | 41/44 | 12.33 |

There were no forecasts on 2014-04-24 or 2014-04-29. Omitting one
contributing date leaves 93.2–100% of comparisons shared. The range
describes the influence of the five dates. Treating the 51 forecasts
as independent trials would ignore both dates and repeated peers.

## How we linked the rows

We used the [seven development dates](README.md#which-recordings-count).
Before checking any ending, match recorder (`REC` first six characters),
onset and both initial gaps within 1 ms each, following
[#114](../theories/failed/masked.md). Require a unique candidate
in both directions. The row numbers below count the CSV header as 1.

- Of 3,030 S01 and 2,992 S19A rows, 13 and 2 lacked two positive
  initial gaps. Another 34 and 7 had no candidate. There were 2,983
  unique links and no ambiguity. Shifting S19A by ±30 s gave zero links.
- Only after linking, compare every cumulative click time including
  the onset. Of the 2,983 pairs, 2,921 agreed exactly in decimal
  seconds, seven more within 1 ms, 44 differed in length and 11 had
  unusable intervals. With onset alone on the same eligible rows,
  ten rows per table lost unique assignment to ambiguity; 2,980 links
  remained and the same 48 complete comparisons survived.
- Among calls with at least nine clicks (198 / 208), exclude missing
  fields (0 / 1), nonpositive internal intervals (0 / 6), repeat
  recorder views (11 / 10) and failed openings (72 / 82). As in the
  benchmarks, the view screen drops later different-tag rows of equal
  length on the same day with all gaps within 2 ms (strict). This is
  a reproduction convention; it need not identify the same sound.
- Of 115 / 109 eligible, 41 / 39 never triggered. The raw scores
  were 71/74 and 65/70. A further 20 / 19 lacked controls. We required
  the same trigger, remaining count and mapped peer set with complete
  matching times. Peer order and remaining counts also agreed for
  all 48. In 47, even exact decimal equality held throughout. The
  exception was S01 404 → S19A 398. All 131 S19A peer uses had exact
  counterparts in S01, including the replacement peer below.

### Every difference in the forecast lists

- **Three peer changes, 2015-03-02.** S01 42, 45, 398 → S19A 42, 45,
  394. At click 15, S01 400 had two clicks left. Its counterpart 396
  fails validation. S19A 871 (S01 881) enters with three left. The
  other two peers, 470 and 129, correspond to 476 and 129. Each
  expectation falls from 2/3 to 1/3. All three forecasts still hit.
- **Three S01 matched hits drop out.** Lines 400 and 401 lead into
  the same incomplete retagged row. Line 2494 maps to 2459, where an
  interval of about 2.8 microseconds at position four fails the 15 ms
  minimum. The lost hits had expectations 0, 0 and 1/2. Their removal
  costs 2.5 excess hits; the peer changes add one back.
- **Without peers**, 17 forecasts agree, including one miss (1844 →
  1814). S01 3219 maps to 3313 with a zero at interval 18. Lines
  1362 and 1363 become a single miss on 1347, detailed below. Line
  3132 never triggered; 3228 does and misses with 13 left. Both
  matched misses are shared: 477 → 471 with four left, 1762 → 1734
  with three. These account for all five retagged misses.

## Where a marked ending falls inside a longer row

The first calculation could not link the starts on both sides of any
of the three short W01 intervals flagged in our reconstruction of
[#173](https://github.com/DenisSergeevitch/whales2human/issues/173).
We then [fixed a second check](w01-overlap-plan.md#follow-up-after-linking-before-looking-for-internal-clicks).
Take each consecutive pair in S01 within the same full `REC` and
local `Whale` label, sorted by start then line. Retain all recorder
views, including one extra W01 hit (72/75 raw). Of the 72 hits,
66 have a next row. Search inside each S19A row on that recorder for
the last two and next two clicks in succession, each within 1 ms of
its absolute time. Stop reading at a missing or nonpositive interval.

| S01 interval | All pairs | Too short to check | Inside one S19A row / checked after a hit | Inside / checked after other rows |
| --- | ---: | ---: | ---: | ---: |
| Negative | 1 | 0 | 0/0 | 0/1 |
| 0 to <600 ms | 11 | 0 | 3/3 | 7/8 |
| 600 to <1,200 ms | 50 | 4 | 0/0 | 13/46 |
| ≥1,200 ms | 2,668 | 5 | 0/63 | 0/2,600 |

Of 2,730 pairs, 2,721 could be checked. All 23 matches were unique
and extended to every click in both S01 rows. They occupy 21 S19A
rows. Neither 30 s shift gave a match. Many short cuts change even
outside W01. A match here says nothing about which annotation is right.

| S01 lines | Gap, ms | S19A line, split after click | S19A gap, ms | Clicks after S01 trigger: S01 → visible in S19A | Largest time difference, µs |
| --- | ---: | --- | ---: | ---: | ---: |
| 400→401 | 325.5534 | 396, 17 | 325.5500 | 1 → 24 | 3.4 |
| 401→402 | 392.4883 | 396, 35 | 392.4750 | 2 → 7 | 16.7 |
| 1362→1363 | 502.8320 | 1347, 21 | 502.8344 | 1 → 19 | 2.4 |

No separate start on the recorder falls strictly inside any of the
three S01 intervals in either table. There are **two stretches**:

1. `sw061b002_14375`, 2015-03-02. The 17 + 18 + 5 clicks align to
   the 40 recoverable times of 396. Its `nClicks` says 54, `ICI40`
   is zero and there is no `ICI41` column. The first 39 gaps already
   sum to `Duration`. The original decisions at clicks 16 and 33
   of this concatenation each have more than two later marks. The
   second decision is internal to the row. Neither is a scored #78
   decision. We cannot infer another 14 clicks from a count field.
2. `sw078a001_3209`, 2015-03-19. The 21 + 18 clicks align to all
   39 times of 1347. At click 20 the same forecast goes from one
   remaining click to 19. This is a scored counterexample without
   matched peers. The second S01 onset is internal to 1347.

### The missing short pair stays missing

S01 3134→3135 has a 471.4999 ms interval. On inspection, the nine
times of 3132 agree with the first nine of 3228, but the next two
seven-click patterns appear **647.9380–647.9761 ms earlier** in
3228. We [specified a diagnostic after seeing this](w01-overlap-plan.md#diagnostic-for-the-one-missing-short-pair).
Subtract the first time in each 14-click block. Among 661 blocks
(75 on that recorder), only 3228 positions 10–23 fit the full
relative pattern within 1 ms. Reversing the intervals gave zero.
Its sum of gaps agrees with `Duration` to within 10⁻¹⁵ s. The offset
does not apply to the first nine clicks. The origins of this
discrepancy are unknown. We left the absolute link rejected.

## Interpretation and replay

[#149](https://github.com/DenisSergeevitch/whales2human/pull/149)
counts same-label returns. [#107](https://github.com/DenisSergeevitch/whales2human/pull/107)
and [#167](https://github.com/DenisSergeevitch/whales2human/pull/167)
propose moving cuts by rule. Here the longer sequences are visible
in the other table. This supports a narrower reading of [#78](https://github.com/DenisSergeevitch/whales2human/pull/78):
the arithmetic reproduces, while the comparison gives very little
independent information about the choice of boundary. Shared timing
could reflect common source marks or agreement on clear calls.
We cannot infer the editing history, caller, recipient, path, echo,
or acoustic silence. Keep W01's annotation result and T03 open.
Check the two stretches against continuous audio with blind labels
and independently assigned voices. Test generalization on new dates.

Use the exact CSVs linked under [S01](../SOURCES.md#s01-dominica-dialogues)
(Sharma et al., Project CETI and Dominica Sperm Whale Project, 2024,
`7228c8e`) and [S19A](../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant, 2026, `aab40e2`). Standalone
CSV terms are unclear; keep inputs outside the repository. Optionally
save [@siriusfreak's case list](https://github.com/siriusfreak/whales2human/blob/a92a3d9d40c2ca3f463e4182afe35b0a4a16e239/experiments/retagged-closing-cases.csv)
beside them. The program checks file hashes and never needs network
access. Python 3.11+ standard library. Set `D` to the input directory.

```sh
python3 -I experiments/w01_overlap.py \
  "$D/sperm-whale-dialogues.csv" \
  "$D/dswp-2014-2016-retagged-maor-2025.csv" \
  --details --manifest "$D/retagged-closing-cases.csv"
```

Omit `--manifest` for the two-table replay. Omit `--details` for
summaries. Expect `S19A shared fraction 48 / 51` for both links.
`case` records give source, line, date, tag, trigger **gap** number
(click minus one), clicks left, ordered peers, their remaining counts,
expectation (ignore for no peers), linked line, timing and verdict.
`pair` lists the primary links. `edge` gives both S01 lines, interval
band (0–3 in table order), hit flag and match count or `short`.
`cross` gives each internal match in seconds. No manual matches enter.

A separate local calculation used integer time, SQL `lead()` by
start, a search anchored on the last click before the cut and peer
ranks from rounded gaps in integer units. It agreed on all 2,983
primary links, all 144 forecasts with peer lists, all 2,730 adjacent
pairs, 23 crossings and both pattern searches. All 70 #78 cases
agreed with its pinned manifest. This checks computation on the same
source tables.
