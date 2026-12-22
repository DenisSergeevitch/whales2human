# Other-role pause as a cue for a role change — not supported

**The other whale's most recent pause does not tell you what this whale will
do next.** On 1,912 primary starts (1,198 role changes) across all 14
 dates of the pinned recordings, adding the other local role's most recent pause to a baseline
that already knows the focal's own prior pause, its own last-ICI, its own
count and the two roles' shared rhythm lowered the date-mean Brier loss by
**−0.000381** (i.e. it made the forecast slightly *worse*), and the gain was
positive on only **7 of 14** dates. A permuted control — the same pause
value copied from a different start — beat the actual pairing. The cue is
retired as evidence that one whale's pause predicts another's next role
change. This is **exploratory**: every recording was used before.

@i-nlald-dev · 2026-12-22 · [Pre-score plan, committed before any score](../../experiments/other-pause-plan.md) · [Replay](../../experiments/other_pause.py) · Independent check [other_pause_check.py](../../experiments/other_pause_check.py) · Related: [shared rhythm](../current/shared-rhythm.md), [who calls next after a pause](../current/shared-pause.md)

*Corrected after review of [#1625](https://github.com/DenisSergeevitch/whales2human/pull/1625) (review 6466494687): the role is now taken from `Whale` only, and dates written with Hebrew month names are treated as known. The verdict is unchanged.*

## The question

When one local role marks a new coda, does the *other* role's most recent
pause (the silence between its last two completed codas) improve the
forecast of whether the new coda changes the focal's role, **beyond** the
focal's own prior pause, its own last-ICI, its own count, and the two
roles' shared rhythm?

The rival explanation is the one the baseline B already encodes: role
changes follow each animal's **own** repetition schedule and the **shared**
activity state, not the other animal's internal clock. A genuine listener
cue would require the other role's pause to carry information about the
other's next start that is not already in those quantities.

## Data and counts

[S19A](../../SOURCES.md#s19a-retagged-deployment), pinned SHA-256
`17b37605…9856`, all 23 tags. The role comes from `Whale` only:
`Whale == 1` is the tag wearer (role 1) and every `Whale >= 2` is merged
into the other role (role 0) — the file runs to `Whale` 11, so the other
role is a merged "not the wearer" class, not a single identified animal.
`Focal` is not required: it is blank on 157 rows (all `Whale >= 2`), and
where present `Focal == 1.0` exactly when `Whale == 1`. After the clean
screen (2–41 clicks, positive inter-click intervals, and the intervals
summing to the stored duration to 1e-3 s), 3,919 rows remain; 7 sit in
ties (duplicate start within one `(Tag, REC)` group; the first in file
order is kept) and are dropped. Within unbroken series — starts at most
10 s apart, measured start-to-start within one `(Tag, REC)` group —
**2,092 starts** have at least three prior marks in the same series
(index `i >= 3`). **1,912** of them have both roles present in the prior
history, the focal role with at least two prior codas (so `v` is
defined) and the other role with at least two prior codas (so its most
recent pause is defined). All 14 dates are known: the month may be
written with a Hebrew name, `מרץ` = 03 and `מאי` = 05. The primary result
uses all 1,912 across **14** dates, **1,198** of them role changes. All
views of one date stay in one fold.

### Definitions (as run)

- `u` — pause before the start X: `X.start − C.end`, where C is the
  immediately preceding mark.
- `v` — the focal role's own prior pause: between the two most recent
  codas of C's role before X (C itself and the previous coda of the same
  role), regardless of which role B (the mark before C) belongs to.
- `count` — click count of the most recent coda of C's role (C itself).
- `last_ic` — log of the last inter-click interval of that same coda.
- `repeat` — 1 if C and B have the same role; `phase` — 1 if A and B
  differ in role, where A, B, C are the three marks before X.
- `o_pause` — pause between the two most recent codas of the other role
  before X.
- Ridge: each feature is standardised with the training dates' mean and
  population standard deviation (divide by `n`; scale falls back to 1.0
  if the SD is below 1e-10); the response is centred; ridge penalty 0.05
  on the standardised design; predictions clipped to [0, 1]. Leave-one-date-out, averaged by test date.
- Permuted control: seed `20261222`, stratum `(date, count)` — each
  row's `o_pause` is redrawn from another row of the same date and
  focal count, preserving the marginal distribution and the focal
  history while breaking the specific pairing.

## Scores

Leave one date out, lower Brier is better, standardisation on the training
dates only, ridge 0.05, averaged by test date.

| Comparison | Starts | Dates | Mean gain (B − B+O) | Dates improved |
| --- | ---: | ---: | ---: | :---: |
| B (focal's own history + shared rhythm) | 1,912 | 14 | — | — |
| **B + other role's most recent pause** | **1,912** | **14** | **−0.000381** | **7 / 14** |
| delete-one min | — | — | −0.000444 | — |

Per-date Brier (B vs B+O):

| date | n | switches | B | B+O | gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 01-04-2015 | 125 | 104 | 0.144036 | 0.143913 | +0.000122 |
| 02-03-2015 | 794 | 475 | 0.193555 | 0.193928 | −0.000373 |
| 07-04-2015 | 26 | 16 | 0.110928 | 0.111189 | −0.000260 |
| 10-04-2015 | 101 | 76 | 0.147584 | 0.147258 | +0.000326 |
| 12-04-2016 | 49 | 28 | 0.155334 | 0.155792 | −0.000459 |
| 12-05-2016 | 21 | 12 | 0.149866 | 0.149677 | +0.000189 |
| 13-05-2016 | 23 | 16 | 0.143728 | 0.143506 | +0.000222 |
| 16-04-2014 | 100 | 52 | 0.189186 | 0.190598 | −0.001412 |
| 19-03-2015 | 114 | 75 | 0.219370 | 0.221294 | −0.001925 |
| 24-04-2014 | 26 | 21 | 0.103289 | 0.102841 | +0.000448 |
| 24-04-2016 | 15 | 11 | 0.136929 | 0.138366 | −0.001438 |
| 26-03-2015 | 253 | 173 | 0.149901 | 0.149818 | +0.000083 |
| 29-04-2014 | 55 | 20 | 0.156073 | 0.156932 | −0.000859 |
| 31-03-2015 | 210 | 119 | 0.147198 | 0.147194 | +0.000004 |

The consistency rule required a positive mean gain, positive on a strict
majority of dates, and positive after deleting each single date. It fails
all three: the mean gain is negative, 7/14 is not a strict majority of
14, and the delete-one minimum is negative.

## The control that breaks the link

Re-scoring with the other role's pause value **copied from a different
start** (same date, same focal count stratum, so the marginal
distribution and the focal's own history are preserved but the specific
pairing is broken) gives B+O(perm) = 0.153182 (main scorer; 0.153372 in
the independent check), which **beats** the actual B+O = 0.153736. The
pairing of the other role's pause to the focal's start is therefore not
doing any of the work; if anything the extra term adds noise. This is
one of the pre-registered disproof conditions.

## Sensitivity: distinct Whale identities

The primary test merges every Whale >= 2 into one other role. The
sensitivity run (--sensitivity) instead uses distinct Whale ids:
y is a change of Whale, /last_ic/count come from the two most
recent codas of C's Whale, and o_pause from the two most recent codas
of the Whale of the most recent prior coda not by C's Whale. On 2,301
starts (1,644 switches) over the same 14 dates the gain is **−0.000023**,
positive on 7/14 dates, delete-one minimum −0.000112 — FAIL as well, and
the permuted control is slightly worse than the actual pairing
(0.148547 vs 0.148479). Merging the other role is therefore not what
carries the negative result.

## What this does and does not say

- It does **not** prove that one whale's timing cannot matter to another.
  It shows that this particular cue — the other role's most recent pause,
  measured at the focal's start — does not add beyond the focal's own
  schedule and shared rhythm on these recordings.
- It is a **reanalysis of reused recordings**, not an independent
  replication, and the role labels are local to each deployment, not
  identified animals. The "other role" merges every `Whale >= 2` on a tag.
- It does **not** contradict [T-1268](../current/shared-pause.md), which
  found that the *focal's own* pause before a start predicts a role change
  on the low edge of its range. Here the cue is the *other* role's pause,
  a different quantity.
- A recorder hearing a pause does not demonstrate a particular whale
  heard it; this test scores the timing of the marks, not a causal path.

## Reproduction

```sh
python3 -I experiments/other_pause.py <retagged.csv>
python3 -I experiments/other_pause_check.py <retagged.csv>
```

Both must reproduce the cohort (2,092 / 1,912 / 1,198 switches over 14
dates), the 14 per-date Brier values, the mean gain −0.000381, the 7/14
split and the FAIL verdict. The `_check` script is a separate
implementation that recounts the decisive rows.

## Sources

Reuse [S19A](../../SOURCES.md#s19a-retagged-deployment) Assayag, Gero,
Paradise & Diamant 2026 at the pinned checksum
`17b37605…9856`. Fields `Tag`, `Date`, `REC`, `TsTo`, `nClicks`,
`ICI1–ICI40`, `Whale` (role; `Focal` not used). No new source and no
source rows redistributed.
