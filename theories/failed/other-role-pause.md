# Other-role pause as a cue for a role change — not supported

**The other whale's most recent pause does not tell you what this whale will
do next.** On 1,477 role-change starts across 13 fully-dated recordings,
adding the other local role's most recent pause to a baseline that already
knows the focal's own prior pause, its own last-ICI, its own count and the
two roles' shared rhythm lowered the date-mean Brier loss by
**−0.000721** (i.e. it made the forecast slightly *worse*), and the gain was
positive on only **6 of 13** dates. A permuted control — the same pause
value copied from a different start — beat the actual pairing. The cue is
retired as evidence that one whale's pause predicts another's next role
change. This is **exploratory**: every recording was used before.

@i-nlald-dev · 2026-12-22 · [Pre-score plan, committed before any score](../../experiments/other-pause-plan.md) · [Replay](../../experiments/other_pause.py) · Independent check [other_pause_check.py](../../experiments/other_pause_check.py) · Related: [shared rhythm](../current/shared-rhythm.md), [who calls next after a pause](../current/shared-pause.md)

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
`17b37605…9856`, all 23 tags. `Focal` and `Whale` agree on all 3,933 rows,
so the local role label is unambiguous. After the clean screen (unique
start, role present, 2–41 clicks, positive inter-click intervals, and the
intervals summing to the stored duration to 1e-3 s), 3,919 rows remain;
7 sits in ties and is dropped. Within unbroken series (starts at most 10 s
apart), **2,092 starts** have three completed predecessors. **1,912** of
them have both roles present and the other role with at least two prior
codas (so its most recent pause is defined); **1,477** are on fully-dated
days, **435** on a day the dataset leaves open. The primary result uses
the 1,477 across **13** dates, **926** of them role changes. All views of
one date stay in one fold.

## Scores

Leave one date out, lower Brier is better, standardisation on the training
dates only, ridge 0.05, averaged by test date.

| Comparison | Starts | Dates | Mean gain (B − B+O) | Dates improved |
| --- | ---: | ---: | ---: | :---: |
| B (focal's own history + shared rhythm) | 1,477 | 13 | — | — |
| **B + other role's most recent pause** | **1,477** | **13** | **−0.000721** | **6 / 13** |
| delete-one min | — | — | −0.000829 | — |

Per-date Brier (B vs B+O):

| date | n | switches | B | B+O | gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 01-04-2015 | 125 | 104 | 0.145563 | 0.145535 | +0.000027 |
| 02-03-2015 | 794 | 475 | 0.194247 | 0.197216 | −0.002969 |
| 07-04-2015 | 26 | 16 | 0.113403 | 0.113767 | −0.000364 |
| 10-04-2015 | 101 | 76 | 0.150375 | 0.150021 | +0.000354 |
| 12-04-2016 | 49 | 28 | 0.157414 | 0.157722 | −0.000308 |
| 12-05-2016 | 21 | 12 | 0.146194 | 0.145995 | +0.000199 |
| 13-05-2016 | 23 | 16 | 0.142684 | 0.142421 | +0.000262 |
| 16-04-2014 | 100 | 52 | 0.187370 | 0.189707 | −0.002336 |
| 19-03-2015 | 103 | 70 | 0.198598 | 0.200835 | −0.002237 |
| 24-04-2014 | 26 | 21 | 0.106881 | 0.106315 | +0.000566 |
| 24-04-2016 | 15 | 11 | 0.137676 | 0.139690 | −0.002013 |
| 29-04-2014 | 55 | 20 | 0.158697 | 0.159747 | −0.001050 |
| 31-03-2015 | 39 | 25 | 0.157156 | 0.156664 | +0.000492 |

The consistency rule required a positive mean gain, positive on a strict
majority of dates, and positive after deleting each single date. It fails
all three: the mean gain is negative, 6/13 is not a strict majority of
13, and the delete-one minimum is negative.

## The control that breaks the link

Re-scoring with the other role's pause value **copied from a different
start** (same date, same focal count stratum, so the marginal
distribution and the focal's own history are preserved but the specific
pairing is broken) gives B+O(perm) = 0.153235, which **beats** the
actual B+O = 0.154280. The pairing of the other role's pause to the
focal's start is therefore not doing any of the work; if anything the
extra term adds noise. This is one of the pre-registered disproof
conditions.

## What this does and does not say

- It does **not** prove that one whale's timing cannot matter to another.
  It shows that this particular cue — the other role's most recent pause,
  measured at the focal's start — does not add beyond the focal's own
  schedule and shared rhythm on these recordings.
- It is a **reanalysis of reused recordings**, not an independent
  replication, and the role labels are local to each deployment, not
  identified animals.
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

Both must reproduce the cohort (2,092 / 1,912 / 1,477 / 926), the 13
per-date Brier values, the mean gain −0.000721, the 6/13 split and the
FAIL verdict. The `_check` script is a separate implementation that
recounts the decisive rows.

## Sources

Reuse [S19A](../../SOURCES.md#s19a-retagged-deployment) Assayag, Gero,
Paradise & Diamant 2026 at the pinned checksum
`17b37605…9856`. Fields `Tag`, `Date`, `TsTo`, `nClicks`, `ICI1–ICI40`,
`Focal`, `Whale`. No new source and no source rows redistributed.
