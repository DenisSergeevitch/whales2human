# T-1093 · Do one unit's identity codas forecast another unit the next day?

**Retire this forecast.** On 40 reserved field dates (2010 to March 2015), knowing how much more or
less than usual a Dominica unit used its clan identity coda (1+1+3) did not help forecast whether a
different identified unit would be logged on the next field day. Against a forecast from the presence
log alone, the frozen rule **lost 0.0052 nats per date** (95 % date-bootstrap interval −0.046 to
+0.035). 3,630 of 10,000 within-year cue shuffles did at least as well (p = 0.363). On the
development dates the fitted cue pointed the **opposite way** to the prediction (b = −0.887).
Turning it the predicted way afterwards added nothing either (−0.0002 nats versus ignoring the cue).

@prokopchukalexan · [PR #1093](https://github.com/DenisSergeevitch/whales2human/pull/1093) · 2026-12-22 ·
[frozen plan](../../experiments/unit-arrival-plan.md) at commit `44f78c93`, scorer frozen at
`1737eb78` before the reserved score · [replay](../../experiments/README.md#unit-presence-and-identity-codas).
Analysis by Claude Opus 5.5 for the owner.

## The idea and its rival

Dominica's EC1 clan uses the 1+1+3 rhythm as its clan identity coda
([Gero, Whitehead and Rendell 2016](../../SOURCES.md#s24g-identity-cues)), and identity codas have
been argued to mark groups to one another ([Hersh et al. 2022](../../SOURCES.md#s02-pacific-codas)).
Our conjecture, not a published result: a unit uses more identity codas than its own norm when other
units are within hearing range, so the field team is then more likely to meet a different unit the
next day. A related within-encounter test, [T-189](identity-reply.md), found no faster replies after
1+1+3.

The rival is the shared situation. The boat logs the units it finds. When several units are near,
that day's log and recent days already show it, and coda content and the next day's encounters can
both follow from it. The baseline therefore uses only the presence log up to the coda day:
another unit present that day, the number of other units in the previous seven days, the gap to the
next field day (1 or 2 days), the month, and how many field days in a row the caller had already been
logged. It was fitted on 264 unit-days of the 2004–2009 log and recalibrated on the training coda
dates. The cue model adds one term: the unit's 1+1+3 share that day minus its share over all its
earlier coda dates.

Inputs: [S120](../../SOURCES.md#s120-dominica-pulse-intervals) unit presence log (Mevorach et al.
2025) and [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (Sharma et al. 2024;
DSWP field data). The two files had not been joined here before.

## What was scored

| Split | Coda dates | EC2 unit | No EC1 unit with ≥ 10 codas today and earlier | Next field day > 2 days | Scored | Another unit next day |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Training 2005–2009 | 43 | 2 | 13 | 1 | 27 | 8 |
| **Reserved 2010 – 2015-03-31** | 47 | 3 | 4 | 0 | **40** | **22** |
| Spent, from 2015-04-01 (F04 rule) | 7 | 1 | 0 | 0 | 6 | 3 |

Deviation from the plan: the scorer's reserved window starts on 2010-01-01, the frozen plan's on
2010-01-20. The only coda date in between, 2010-01-16, has no qualifying unit and no log row, so no
scored date changes. Under the plan's own range the reserved row reads 46 coda dates and 3 without a
qualifying EC1 unit, instead of 47 and 4.

The date strings are day/month/year: 100 of 101 then match a log row, and the four dates written in
two formats merge into 97 dates. Every scored date has a log row. Each date is one forecast. Units
recorded on the same date stay together, and the outcome excludes all of them.

## Result

Gain = baseline log loss − cue log loss, mean per date (positive favours the cue).

| Comparison on the 40 reserved dates | Gain (nats/date) |
| --- | ---: |
| **Frozen cue rule** (b = −0.887 from training) | **−0.0052** (Brier −0.0008) |
| Within-year permutation of the cue, 10,000 draws | p = 0.363 |
| Wrong date: same unit's cue from its nearest other reserved date | +0.0315 |
| Reverse time: the cue "forecasting" the previous field day (36 dates, b = −0.190) | +0.0043 |
| Training dates, in sample (27) | +0.0097 |

The baseline beat the training base rate on the reserved dates (log loss 0.751 against 0.827), partly
because the two splits have different base rates. 3,630 of 10,000 within-year shuffles (36 %) scored
at least as well as the real cue, and the wrong-date control scored +0.0315, above it. That is what no
link looks like. The wrong-date cue carries no real link, yet its +0.0315 exceeds the plan's 0.02 bar:
a gain of that size is within noise on 40 dates. The plan did not say which cue to substitute on dates
with several units; an independent recount that used the other date's whole-date cue got +0.0226.
Every support condition failed: gain below 0.02, p above 0.05, the interval
includes zero, training b negative and the reverse-time gain higher than the forward gain. The sample
met the planned minimum (≥ 25 dates, ≥ 5 of each outcome), so the verdict is **failed**, not
underpowered. The interval still reaches +0.035, so a small true gain cannot be ruled out at this size.

A second implementation, written from the frozen plan alone, matched the cue and outcome on all 73
scored dates (27 training, 40 reserved, 6 spent) and gave the same verdict under three other readings
of the plan: ridge scaled to the mean loss (G = −0.0033), baseline next-day rows capped at 2009
(identical) and the "usual share" taken from training dates only (28 reserved dates, G = −0.0255).
This is a recount of the same data, not a replication.

By year: 2010 +0.0109 (34 dates), 2014 −0.0654 (2), 2015 −0.1116 (4). By the main caller unit, from
A −0.0813 (7 dates) to V +0.0879 (3). No unit has more than 9 dates.

## Counterexamples

| Date | Unit | Cue (share above own norm) | Another unit next day | What it shows |
| --- | --- | ---: | :---: | --- |
| 2010-04-03 | N | +0.712 | no | Highest cue, no other unit |
| 2015-03-26 | U | +0.432 | no | High cue, no other unit |
| 2010-01-22 | V | −0.564 | yes | Lowest cue, another unit came |
| 2010-01-23 | F | −0.445 | yes | Low cue, another unit came |
| 2010-01-20 | A | +0.621 | yes | Fits the idea, but the frozen negative rule lost most here (−0.35) |

Mean cue was +0.035 on the 22 dates followed by another unit and +0.041 on the 18 dates without.

## Post hoc checks (after the frozen score, exploratory)

| Check | Dates | Gain |
| --- | ---: | ---: |
| Cue turned the predicted way (b = +0.887), against b = 0 | 40 | +0.0081 vs +0.0083 |
| b refitted on the reserved dates alone | 40 | b = −0.039 |
| Leave one year out (2005, 2008, 2009, 2010, 2014, 2015) | 8 / 12 / 7 / 34 / 2 / 4 | −0.0085, −0.0068, −0.0520, +0.0047, −0.0356, −0.0449 |
| Drop each main unit in turn | 31–37 | −0.0127 to +0.0110 (best without A) |
| Single-unit dates only | 34 | +0.0065 |
| Without the six S01 dialogue dates of 2014–2015 | 34 | +0.0109 |
| `UNK` counted as another unit | 40 | −0.0127 |
| `-NOISE` codas kept in the share | 40 | +0.0014 |
| Spent dates from 2015-04-01, frozen rule | 6 | +0.0251 |

No variant reaches the 0.02 bar except the six spent dates. The wrong-date control above shows that
0.02 is within noise at this sample size. Their gain comes from a cue pointing the
opposite way from the prediction, and they cannot serve as a test. Leave-one-year-out b was negative
in 5 of 6 folds.
A first run of the leave-one-year-out check wrongly put the three spent April 2015 dates into the
2015 fold (7 dates, +0.0132, b = −0.588). It was fixed to the four January–March dates before this
report. Both numbers are kept here.

## What the comparison cannot exclude

- Codas exist only for units the boat stayed with. The next day's log comes from the same effort.
  Weather, how long the team stayed and where it searched shape both.
- Training dates were 30 % positive (8/27) and reserved dates 55 % (22/40). The training log
  unit-days were 54 % positive. Coda days are a selected subset of field days.
- The log marks identified units the team found, not every unit within hearing range. A unit absent
  from the log may have been nearby.
- Share swings within a unit are large (unit R: 0 of 39 classified codas on 2008-04-10, 156 of 214
  on 2008-04-19). Recording context or annotation selection may drive it more than the whales' choice.
- Coda types and unit labels are retrospective annotations, assigned to the recording rather than to
  each whale. The 2014–2016 rows come from tag recordings in which one coda can appear on two tags.
  This weights the share but cannot change which dates are scored.
- The log changes how it codes units F and U: separate `F` and `U` columns end in 2011-04, and a
  merged `F&U` column starts in 2012-05. The plan's structure audit listed 2015-03-19, 2015-03-26 and
  2015-03-31 as coda dates whose units the log lacked. Reading `F&U` as F and U, only 2015-03-19
  (unit N) is a real mismatch. On 2015-03-26 (caller U, log `F&U`) the same-day "another unit
  present" baseline feature is set only by the merged column. That is one feature on one date; the
  outcome is unaffected.
- One clan only. EC2 dates (units K, P and an unnamed unit) were excluded because the ledger does not
  establish their identity coda.

## Independent check

[unit_arrival_check.py](../../experiments/unit_arrival_check.py) is a second implementation that
does not import the scorer and fits by plain gradient ascent instead of Newton steps. It reproduces
the 264 baseline rows, 27 training and 40 reserved dates, all 40 reserved cue values and outcomes
exactly, b = −0.885 and a reserved gain of −0.0051. It also reproduces the reverse-time result (36
dates, +0.0043). Both scripts were written by the same agent. This checks the arithmetic, not the
judgement calls in the plan.

## What to preserve

In the baseline fit, the caller's run of consecutive logged days had the largest weight (log-odds −2.45
at five or more days, scaled linearly below). As a coefficient of the in-sample 2004–2009 baseline
fit, it reads: the longer the team had followed a unit, the less often another unit appeared next. A decisive new test needs coda catalogues from field days
not yet annotated, ideally 2017–2024 when the log continues. It also needs a within-day design: codas
recorded **before** a second unit was first sighted that day, timed from the field log, rather than a
whole-day share. The 40 scored reserved dates and the 6 scored spent dates are now used for this outcome.

## Transfer check on 2019–20 (S28V): not scorable

**Inconclusive — underpowered by construction; nothing was scored.** The plan was to apply the
frozen T-1093 rule, unchanged (same cue, same baseline features, b = −0.887 and the 2004–2009
baseline weights, no refit), to the Dominica field days of 2019–20 in a second coda catalogue,
[S28V](../../SOURCES.md#s28v-caribbean-repertoires) FULL (Vachon et al. 2022, figshare v1,
`rsos211737_si_002.xlsx`, SHA-256 `0fbb7f49…63c8`, equal to the ledger). A structure-only audit
came first, before any coda type, cue value or next-day outcome was computed. It shows that at most
8 dates could qualify, against T-1093's frozen minimum of 25 scored dates with at least 5 of each
outcome. The check therefore stops at the audit. The 8 dates stay unused for this outcome.

@prokopchukalexan · follow-up to [PR #1093](https://github.com/DenisSergeevitch/whales2human/pull/1093) ·
2026-12-22 · [audit script](../../experiments/unit_arrival_2019.py) ·
[replay](../../experiments/README.md#unit-presence-and-identity-codas-201920-transfer-audit).
Analysis by Claude Opus 5.5 for the owner.

| Step | Count |
| --- | ---: |
| FULL rows, all years and islands | 18,063 |
| 2019–20 rows | 6,181 |
| … recorded at Dominica (`LocName` = DOM) | 1,537 on 19 dates (2019: 15, 2020: 4) |
| … of these dates in S01 | 0 (S01 ends 2016-05-13; all 69 S28V Dominica dates of 2005–2016 are S01 dates) |
| Dominica dates without a presence-log row | 8 (2019-02-13, 02-17, 03-08, 03-31; 2020-02-12, 02-21, 03-07, 03-10) |
| Log row, but no log unit on the codas (`FVUnit` UNK) | 2 (2019-04-19, 04-20) |
| Log row, unit L: no S01 history, so no "usual share" | 1 (2019-04-13) |
| **Could qualify** (log row, next row 1 day later, EC1 unit with ≥ 10 earlier S01 codas, ≥ 10 codas that day) | **8**, all in 2019-04-14 … 2019-05-04 |
| … of which the joint label `F-U` (codas not split between units F and U) | 4 |
| Most generous count (UNK read from the log, L allowed without history) | 11 |

`FVUnit` letters match the presence log columns directly (A, J, N, L, Z; `F-U` = the log's `F&U`
column); numbered groups (2, 19-L, 23) have no log column, and L and Z have no S01 history. The
"≥ 10 codas that day" count uses all codas, because S28V has no coda-type or noise label; it is an
upper bound on the frozen rule's classified count. All 4 dates of 2020 lack a
log row (the log has 13 rows that year). Even adding the 6 Dominica dates of 2018 in S28V that have a
log row (outside this check, labels not inspected) would leave at most 17.

Because the minimum could not be reached, three further steps were **not** taken: no rule was
derived on S01 to assign the 1+1+3 type from `NumClicks` and ICIs (S28V has no coda-type column),
no plan was frozen and no gain was computed. A score on 8 dates from one three-week field period,
4 of them under a joint F-U label, could not separate "no transfer" from a gain of the size T-1093's
interval still allows (up to +0.035 nats per date on 40 dates).

Prior exposure: an ad hoc listing of the 2019 dates, made before the committed script (which
prints no log units), showed the presence row of each coda date. Because the dates are consecutive,
this showed the next-day row for 2019-04-13 and 2019-04-18 (and
the two UNK dates). For 2019-04-18 (unit N, one of the 8) the next-day outcome was therefore seen.
No coda share was computed on any 2019–20 date.

What would make the transfer check decisive: coda catalogues for the field days of 2017–2024 that the
presence log covers (S28V adds only 2018–20 and mostly other islands), with unit labels per encounter
and either a coda-type column or a type rule frozen and checked on S01 before use. The 8 dates above
can be pooled with them; the frozen minimum of 25 scored dates applies to the pooled total.
