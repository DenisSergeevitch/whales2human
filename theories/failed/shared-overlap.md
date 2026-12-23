# T-457 · Shared clicks do not explain other voices starting inside the tag wearer's codas

**Retired explanation, exploratory.** Owner @Takexito · [#457](https://github.com/DenisSergeevitch/whales2human/pull/457) ·
[frozen plan](../../experiments/shared-overlap-plan.md) · [scorer](../../experiments/shared_overlap.py) ·
[independent checker](../../experiments/shared_overlap_check.py) · [replay](../../experiments/README.md#shared-click-overlap).

## In plain words

A tag on a sperm whale records the wearer's own codas loudly, plus the codas of other whales nearby.
Earlier work ([#104](https://github.com/DenisSergeevitch/whales2human/pull/104)) found that a second
whale often starts a coda *while* the first is still calling, more often than chance. If that is real,
whales do not strictly take turns; it would not by itself say whether they join a call on purpose or
simply call in the same busy stretch. (Earlier version of this sentence: "If true, whales overlap on
purpose (chorus) rather than strictly taking turns.") But an annotation artefact could
produce the same pattern: some rows marked as "another whale" may really be the wearer's own clicks
labelled a second time. Such a row would start inside the wearer's coda by construction.

We tested this artefact explanation directly. On the [S19A](../../SOURCES.md#s19a-retagged-deployment)
tags, other voices started inside the wearer's codas **313 times against 179.2 expected** (1.75×).
Removing every row that shares at least two clicks (within 1 ms) with a wearer coda, or copies one,
removed only **4.7%** of that excess. The excess remains **1.72×** (304 vs 176.5) among other-voice rows
that share fewer than two clicks with a wearer coda and copy none. These screened rows are not fully
separate from the wearer's clicks: 53 of the 304 screened onsets inside wearer codas still have at least one
click within 1 ms of a wearer click (earlier version: "whose clicks are independent of the wearer's").
So the double-annotation explanation fails, and the
excess is **consistent with** genuine overlap by other whales. This result refutes only the
shared-click explanation. It does not show why they overlap, or that the wearer heard them.

Where inside the wearer's coda the excess sits matters (post hoc, added after review of #457). About
**96% of the excess comes from onsets within 0.5 s of the wearer's start**: 217 against 87.95 expected
there, but only 96 against 91.26 (1.05×) later in the coda. This agrees with [T-124](https://github.com/DenisSergeevitch/whales2human/pull/124) ([near-coda addendum](../current/reply-gap.md#addendum--near-coincident-codas-no-copied-sequences-the-overlap-excess-is-fragile)), which
found on these same recordings that the overlap excess depends on other codas starting within 0.5 s
of a wearer coda. So these counts give little support to other whales *joining a coda in progress*;
the excess is mostly near-simultaneous starts. Those may be real voices starting together, or
artefacts that sit near the wearer's start which our click screen does not catch (T-124 found no
copied gap sequences there and only a small same-voice excess). Without the dominant date the later
part is 63 against 47.70 (1.32×), so a smaller mid-coda excess on the other dates is not excluded.
(Earlier version of this paragraph: "Much of the excess is already present when onsets are moved by
just 2 s (post hoc, below), so other voices clustering around an ongoing exchange and deliberately
joining a coda in progress both remain compatible with these counts.")

## Question and prediction

- **Unit:** an annotated other-voice coda onset on the wearer's own tag (a case, not an animal).
- **Observed O:** cases whose onset lies inside a retained wearer coda (first to last click).
- **Expected E:** exact expectation under a circular rotation of the other-voice onsets within their
  activity cluster (gap rule 30 s, shift at least 2 s from zero). The wearer's codas stay fixed. Time
  occupied by wearer rows that are excluded (unknown end, duplicate-flagged or blank role) is
  removed from both O and E.
- **Annotation explanation (H_dup)** predicted that removing shared-click and echo-like rows takes
  away at least half of the excess O − E (F ≥ 0.5). The rival (real overlap) predicted that F < 0.5
  and that the screened ratio stays above 1, also without the dominant date.

## Result

| Measure | All cases | Screened (no shared clicks, no echo copy) |
| --- | ---: | ---: |
| Cases | 1,706 | 1,682 |
| Onsets inside wearer codas, O | 313 | 304 |
| Expected, E | 179.210 | 176.498 |
| O / E | **1.747** [1.494, 2.253] | **1.722** [1.475, 2.217] |
| Excess O − E | 133.79 | 127.50 |

Brackets are 95% date-bootstrap intervals (10,000 draws over 14 dates). The share of the excess
removed by the screen is **F = 0.047** [0.010, 0.115].

Without the dominant date (2015-03-02, sw061b, 843 of 1,706 cases), O/E is 2.078 for all cases and 2.047
screened, with F = 0.049. **Frozen verdict: annotation does not explain** (H_dup refuted).

### By date

| Date | Cases | O all | E all | O screened | E screened | Shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 84 | 22 | 8.229 | 22 | 8.229 | 0 |
| 2014-04-24 | 17 | 10 | 4.686 | 10 | 4.686 | 0 |
| 2014-04-29 | 21 | 0 | 0.433 | 0 | 0.433 | 0 |
| 2015-03-02 | 843 | 118 | 85.374 | 116 | 84.678 | 7 |
| 2015-03-19 | 112 | 23 | 12.965 | 23 | 12.844 | 1 |
| 2015-03-26 | 172 | 66 | 30.259 | 65 | 29.908 | 2 |
| 2015-03-31 | 135 | 16 | 9.330 | 16 | 9.236 | 4 |
| 2015-04-01 | 70 | 6 | 5.137 | 5 | 4.545 | 3 |
| 2015-04-07 | 29 | 2 | 1.199 | 2 | 1.160 | 1 |
| 2015-04-10 | 84 | 23 | 10.493 | 19 | 9.765 | 5 |
| 2016-04-12 | 65 | 15 | 7.344 | 15 | 7.344 | 0 |
| 2016-04-24 | 38 | 1 | 0.450 | 1 | 0.450 | 0 |
| 2016-05-12 | 20 | 7 | 0.751 | 7 | 0.751 | 0 |
| 2016-05-13 | 16 | 4 | 2.559 | 3 | 2.467 | 1 |

O exceeds E on 13 of 14 dates, before and after screening. The exception is 2014-04-29 (0 vs 0.43).
2015-04-01 is barely above (5 vs 4.55 screened). Its two tags, sw091a and sw091b, hold 3 of the 24
shared rows. On sw091a alone, O is below E (2 vs 3.73; screened 1 vs 3.13). The per-tag
table is printed by the scorer. Each date comes from the S01 `Date` column of the tag's codas.

### Counts and exclusions

Of the 2,510 non-wearer rows, 157 had a blank role (all sw133b), 167 were removed by the cross-view
duplicate rule and 18 were in clusters shorter than 10 s. Another 439 were in clusters without a
retained wearer coda, and 23 started in blocked wearer time. That leaves **1,706 retained** (total
reconciled). Of the 1,423 wearer rows, 1,140 are retained wearer time, 2 have unknown ends (S19A lines 182 and
396: a stored zero gap, and 54 clicks with only 40 gaps stored) and 281 are flagged by the cross-view rule. That rule flagged 457 rows in all (equal click
count, every gap within 2 ms on another tag of the same date, both sides). Among retained cases, 24
share clicks with a wearer row and none is an echo-like copy.

### Sensitivity (not used in the verdict)

| Change | O / E all | O / E screened | F |
| --- | ---: | ---: | ---: |
| Cluster gap 15 s | 1.663 | 1.641 | 0.049 |
| Cluster gap 60 s | 1.804 | 1.778 | 0.046 |
| S19A `Bout` column as cluster | 1.595 | 1.575 | 0.050 |
| Shared tolerance 0.5 ms or 2 ms | 1.747 | 1.722 | 0.047 |
| Shared needs only 1 click within 1 ms | 1.747 | 1.560 | 0.326 |
| Minimum rotation 1 s | 1.757 | 1.733 | 0.047 |

### Post hoc checks (added after scoring)

- **One shared click left after the screen** (added after review of #457). The screen removes rows that
  share at least two clicks. Of the 304 screened onsets inside wearer codas, 53 still have at least one
  click within 1 ms of a wearer click (the 62 coinciding inside onsets minus the 9 removed by the
  screen). Removing these as well is the 1-click sensitivity (251 vs 160.88, 1.56×, F 0.33).
- **Lagged copies.** A row that repeats at least 3 of a wearer coda's clicks (each within 1 ms) after
  a constant lag of up to 50 ms would be a surface echo with a different click count. There were 8
  such cases. 2 were not already screened, and 1 of them lies inside a wearer coda. Removing them too
  leaves O/E 303/176.29 = 1.719 and F = 0.053.
- **Single coinciding clicks.** 62 of the 313 onsets inside wearer codas (19.8%) have at least one
  click within 1 ms of a wearer click. The comparison shifts a row's clicks by ±2 s and ±3 s and counts
  only shifts whose onset still lands inside a wearer coda. Its rate depends on which rows are shifted
  (corrected after review of #457):

  | Rows shifted | Shifts still inside a wearer coda | With a coinciding click |
  | --- | ---: | ---: |
  | All 1,706 retained cases (the published comparison) | 492 | 15 (3.0%) |
  | Only the 313 cases inside wearer codas | 87 | 1 (1.1%) |
  | Only the 62 inside cases that coincide | 18 | 1 (5.6%) |

  In every population the observed 19.8% is well above the shifted rate, by roughly 3.5 to 18 times.
  The shifted counts hold only 1 to 15 hits, so no single multiple is reliable. This is consistent with one detected click being assigned to
  both overlapping trains, but it does not identify the cause. Even if all these rows are removed (the 1-click sensitivity), the excess
  stays at 1.56× and F = 0.33 < 0.5. *Earlier version:* "When the same rows are shifted by ±2 s or ±3 s
  and still land inside a wearer coda, the rate is 15/492 = 3.0%. So single shared clicks are about 6.5
  times more common than chance placement gives." The 15/492 came from shifting all 1,706 cases, not
  the same 313 rows.
- **Local time scale** (post hoc, added after review of #457; suggested by
  [@vezmenov](https://github.com/vezmenov), recomputed here with our own code in the scorer and checker).
  For each screened onset u, the onset is moved anywhere within [u − w, u − 0.25 s] ∪ [u + 0.25 s, u + w],
  clipped to its cluster without wrapping. The local expectation is the retained wearer time in that window
  divided by its unblocked time, summed over the 1,682 screened cases (every window had unblocked time).
  The observed count stays 304.

  | w | Local expected | 304 / expected | Dates with O > E |
  | ---: | ---: | ---: | ---: |
  | 0.5 s | 271.205 | 1.121 | 11/14 |
  | 1 s | 235.835 | 1.289 | 11/14 |
  | 2 s | 170.194 | 1.786 | 13/14 |
  | 4 s | 163.618 | 1.858 | 13/14 |

  With the 1-click screen (251 onsets inside), the 0.5 s window expects 225.303 (1.114, 12/14 dates).
  At 0.5 s the dates at or below expectation are 2014-04-29 (0 vs 0.75), 2015-04-01 (5 vs 5.01) and
  2015-04-10 (19 vs 19.50). So most of the excess over the 30 s rotation is already present at a 2 s
  scale, and within about 1 s of the onset other-voice starts are only 12–29% more likely to fall inside
  a wearer coda. A nearby shift can stay inside the same wearer coda, so this is a description of the
  time scale, not a better null and not a refutation. It is compatible with other voices clustering
  around an ongoing exchange; the near-start split below shows that little of the excess lies in the
  later part of a wearer coda.
- **Near-start split** (post hoc, added after review of #457, which pointed to T-124). Each retained
  wearer coda is split into its first 0.5 s and the rest, and O and E (same 30 s rotation null,
  blocked time removed) are counted in each part. The 0.5 s boundary is T-124's near-coda window, but
  T-124 counts starts within 0.5 s in either order, while here the onset must be inside the coda.

  | Cases | First 0.5 s: O / E | Later: O / E | Share of excess in first 0.5 s |
  | --- | ---: | ---: | ---: |
  | All (1,706) | 217 / 87.952 = **2.467** | 96 / 91.258 = **1.052** | 0.965 |
  | Screened (1,682) | 210 / 86.431 = 2.430 | 94 / 90.066 = 1.044 | 0.969 |
  | 1-click screen | 171 / 79.055 = 2.163 | 80 / 81.828 = 0.978 | 1.020 |
  | Without 2015-03-02 (863) | 132 / 46.132 = 2.861 | 63 / 47.705 = 1.321 | 0.849 |

  O exceeds E in the first 0.5 s on 13 of 14 dates, and later in the coda on 6 of 14. The checker
  computes the same split independently. No interval is given; this split was chosen after T-124's
  result and after the reviewer reported these counts, so it is descriptive only.

## What this does and does not show

- It retires one explanation: on S19A, other-voice onsets inside the wearer's codas are not mostly
  double-annotated wearer clicks or echo-like copies. The excess appears on 13 of 14 dates, survives
  dropping the dominant tag and does not depend on the cluster rule.
- It is **consistent with** other whales starting codas while the wearer calls, but almost all of the
  excess is within 0.5 s of the wearer's start (post hoc split above, in line with T-124). It does not
  support a claim that whales join a coda already in progress. It does not separate
  that from other artefacts. For example, an annotator may find quieter overlapping codas more easily
  when they sit inside a loud wearer coda. Alternatively, the 30 s clusters may still group bursts of
  joint activity at a finer scale than the rotation preserves. The sharper cluster rules (15 s, `Bout`)
  lower the ratio somewhat (1.66, 1.60) but do not remove it.
- Missing annotation is not silence. E is computed only over annotated cluster spans, and an empty
  stretch of a cluster is not treated as a quiet one.
- Single coinciding clicks are more common among inside onsets than among shifted rows (19.8% vs
  1.1–5.6%, depending on which rows are shifted). Click-level cues built from overlapping
  rows, as in [#451](https://github.com/DenisSergeevitch/whales2human/pull/451) and
  [#435](https://github.com/DenisSergeevitch/whales2human/pull/435), should screen them.
- These are the same DSWP recordings that [#104](https://github.com/DenisSergeevitch/whales2human/pull/104),
  T-124 and many earlier tests used. This is a check of an explanation on reused data, not a replication on
  new encounters. 843 of 1,706 cases come from one tag (sw061b).

## Note on the frozen plan (2026-12-22)

The [frozen plan](../../experiments/shared-overlap-plan.md) says that #124 studies "the reply gap
*after* a coda ends, not onsets during it". That is incomplete. [T-124](https://github.com/DenisSergeevitch/whales2human/pull/124) ([near-coda addendum](../current/reply-gap.md#addendum--near-coincident-codas-no-copied-sequences-the-overlap-excess-is-fragile)), on main
before this review, also tested near-coincident codas (copies and voice) on these S19A recordings and
found that the overlap excess falls to 0.8–0.94 without codas starting within 0.5 s of a wearer coda.
We missed it when writing the plan. The plan file is left unchanged; this note records the
correction. It does not change the frozen test or its verdict, which concern shared clicks.

## Strongest limitation and next test

The strongest limitation is that the screen only catches artefacts visible in the click times. To
separate real overlap from detection bias, we need audio. The next test would take overlapping
other-voice rows on two dates, starting with those within 0.5 s of a wearer start, verify from the waveform (pulse structure or arrival direction) that
each comes from a different source than the wearer, and then recount O/E on the verified rows.

## Sources

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026; DSWP recordings) and the
`Date` column of [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (Sharma et al. 2024).
The near-start comparison cites T-124 ([#124](https://github.com/DenisSergeevitch/whales2human/pull/124),
@siriusfreak), a result in this repository on the same S19A recordings; no code or numbers were copied.
No rows are redistributed.
