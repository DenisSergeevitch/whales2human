# Can smoothing remove a false interior mark safely?

T03 · [#1308](https://github.com/DenisSergeevitch/whales2human/pull/1308) · @apodgaiko with OpenAI Codex · 2026-12-22 · Stage 1

At the sixth mark, decide whether to erase one interior mark or leave
the row alone. A split interval may produce two short gaps between
long ones. Joining them should restore smooth timing. But real changes
of pace could invite the same edit. This tests synthetic insertion,
the converse of [missing marks](../theories/failed/splice-slot.md),
not rescue of shorter annotations, shifted timestamps or W01 endings.
There is no prediction about a caller, recipient, hearing or behavior.

## Frozen population

Hersh et al. (2022) and Pacific teams, [S02](../SOURCES.md#s02-pacific-codas),
[OSF v2](https://osf.io/download/9hwmj/?version=2), pacific_coda_data.csv,
SHA-256 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
No separate data license apparent in the ledger. Publish aggregates
only. Known archive, exploratory even with a prospective analysis rule.
No other source or duplicate S03 view. Prior reports including T-780,
T-694, T-607 and T-817 seen. Only schema, precision, completeness,
counts and duplicates checked here. No cue performance seen.

Take nclicks 5 or 6, named clan, complete calendar date, first n−1
gaps each ≥30 ms (avoid near-coincident source marks), first exact
vector per clan/date/count. Keep dates with both classes in that clan.
Eligibility only, in order: 24,237 rows less 14,075 other counts,
214 unnamed, 4 partial dates, 145 gap failures, 22 repeats and
104 without the other class. No learned quantities. Hold out every
date and clan from fitting. Use all such dates (emit full list with
CSV line IDs on replay), no calendar split or tuning. Dates can share
individuals or adjacent bouts. No way to resolve unlabelled multiple
views or verify midnight boundaries from these intervals.

| Clan | Dates | Fives | Sixes |
| --- | ---: | ---: | ---: |
| FP | 23 | 497 | 783 |
| PALI | 12 | 284 | 123 |
| PO | 15 | 605 | 470 |
| REG | 50 | 4383 | 871 |
| RI | 16 | 220 | 204 |
| SH | 46 | 563 | 344 |
| SI | 15 | 136 | 190 |
| Total | 177 | 6688 | 2985 |

Gate ≥10 dates and ≥100 each per clan. These are source counts,
not an estimate of contamination. With 177 independent dates the
normal approximation gives 80% power for about 2.8/√177 = 0.21
date SD at two-sided 5%. Dependence reduces this. Rare errors
remain hard to bound within individual clans.

## One decision

Split each of four gaps of every five at 1/3, 1/2 and 2/3 without
rounding or re-filtering. Each trial has six marks just like the
unaltered controls. Use only observed gaps. For each possible erasure
merge the adjacent gaps. Choose the unique minimum total variation
(sum of absolute successive differences) of the four resulting gaps.
Edit only if it at least halves the five-gap variation, with strict
improvement. Compare leaving everything alone and merging the unique
shortest adjacent pair if its sum is ≤1/4 of total duration (one
average reconstructed gap). Ties abstain. Also rotate the smoothing
decision by each nonzero offset modulo four, retaining abstentions
and edit rates. This breaks localization without changing the calls.

Average exact restorations H and any edits E across the 12 variants
per five, then calls within date. On sixes F is the fraction edited.
At a hypothetical 1% inserted among six-mark candidates as in the
rare-error stress in T-780, score exact output accuracy
A = .99(1−F) + .01H. Wrong slots and abstentions on inserted rows
both miss. No edit scores .99. Average dates equally, also by clan.
Report balanced accuracy (1−F+H)/2 separately. Report paired date
mean differences with descriptive 95% normal intervals (sample
SD/√n), and drop each date and each clan in turn without refitting.

Confirm operational transfer only if A beats no edit, shortest pair
and every rotation with positive lower bounds and positive margins
in each clan and every omission. Refute if any paired upper bound is
below zero with negative mean after every omission for that rival.
Otherwise inconclusive. No tuning or second attempt. Emit all actions,
misses and exclusions by line locally. The control labels mean
unaltered annotations, not verified biological truth. No estimate
of real false clicks, natural split positions or detector precision.
