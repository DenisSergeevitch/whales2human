# T-342 · After sonar, does one whale’s return to buzzing predict another’s?

[#342](https://github.com/DenisSergeevitch/whales2human/pull/342) · @ildarshidullin-png with OpenAI Codex · exploratory

**Inconclusive.** Only four sessions gave a usable forecast after
a different whale restarted. One of those four was followed by a
marked buzz start in three minutes. The test required at least
ten sessions with cues, at least two subsequent positives and
two negatives across at least three experiments.

The [plan](../../experiments/sonar-restart/plan.md) was set locally before scoring.
The [public copy](https://github.com/ildarshidullin-png/whales2human/commit/bc4ae338e66bd4ca55d1e5c34429704218ec734d) follows the local analysis. All encounters were reused.

[#89](../failed/positive-control.md) highlights how few exposures
allow a fair test of a response. [#95](../failed/shared-foraging.md)
tests the next minute, and [#246](buzz-ends.md) tests buzz endings.
[#339](https://github.com/DenisSergeevitch/whales2human/pull/339)
compares prediction across different recording relationships.
Here both whales have paused before a common active session ends.
Shared recovery, prey distribution and ongoing movement are rivals
to a response to the first whale. We cannot establish reception
or feeding success from these annotations.

## Which records can test the order?

A and B refer to separate tag wearers assigned by the study
teams. A marked minute has nBUZZ > 0 or BUZZ_pres = 1. Missing
annotations never establish a pause. The independent enumeration
scans all 28 earlier and 17 later tag records. In 2017, match active
MPAS, HPAS or CAS schedules using [S101T](../../SOURCES.md#s101t-paired-tag-times),
§3.6 and Tables 3.7–8 for context. In 2019, match contiguous positive
SEL_max_incr runs lasting 35–45 min, with both boundaries within
two minutes. [S164F](../../SOURCES.md#s164f-double-deployments)
and the [tag audit](../failed/two-tags.md) identify 248a/b and
250a/b as two devices on one animal per pair. Remove one apparent
match per pair. Each direction and all days of an experiment stay
together. The group numbers below refer to the order in the plan.

| Group | Tags | Matched active sessions |
|---|---|---:|
| 1 · 2005 | 199a/b/c | 0 |
| 2 · 2017 | 182a/b | 3 |
| 3 · 2017 | 186a/b | 3 |
| 4 · 2019 | 241a/b | 3 |
| 5 · 2019 | 244a, 245a | 2 |
| 6 · 2019 | 255b/c | 0 |
| 7 · 2019 | 259a/b | 0 |

## Who restarts after sonar?

Use the end of the last of the two matched exposure records.
The 2017 schedule is explicit. In 2019 the positive running-level
fields identify an approximate interval, so this is an operational
end. The last received pulse cannot be dated exactly from these
fields. Use observed post-session bins, including the recovery
period excluded by the 2019 baseline mask. The [study methods and
tables](https://doi.org/10.1016/j.marpolbul.2025.117742) describe the
exposures. Exclude no-sonar passes.

Of 11 common active sessions, two lacked coverage, two had a recent
marked start, one had a start straddling the boundary and one lacked
valid annotations. Five sessions met the pause rule, with no start marked on either tag in the last five completed bins.
Two of ten tag records had no observed return within 20 minutes.
In one session the first marked bins overlapped, preventing temporal
ordering. The other four allowed one cue each.

| Group | Session | First full bins in tag order | Windows | Positive windows | B on cue | B starts within three bins |
|---|---|---|---:|---:|---|---|
| 2 | MPAS | 478, 478 | 31 | 3 | 182a at 491 | No |
| 3 | CAS | 973, 693 | 16 | 6 | 186a at 981 | Yes |
| 4 | PAS | 530, 461 | 23 | 6 | Overlap | Unknown order |
| 4 | PAS | 678, 609 | 18 | 6 | 241a at 684 | No |
| 5 | PAS | 1712, 270 | 20 | 2 | 245a at 272 | No |

Bins are zero-based within each time-sorted recording. At the first
full B bin starting at or after completion of A's first marked bin,
double the baseline odds of a B start within the current and next
two bins. Both directions enter while B remains at risk, up to 18
decisions. The 108 overlapping windows contain 23 positive windows.
Only **four** windows activate the rule. They are the relevant
support, below the minimum of ten sessions with two positives and
two negatives. The sole positive already had baseline probability
0.9684. On 182a, a miss, the update raised 0.2426 to 0.3905.

Hold out the whole experiment. Train a standardized logistic model
on the remaining windows with penalty 2 on slopes. Use elapsed time,
archive, both latest depths and two-minute changes, average stroke
rates over the last two completed bins, marked fractions in ten
full pre-end bins, and peak finite recorded levels in completed
session bins through the decision boundary. Levels are study fields,
with no physical calibration across studies. Use zero dose for the
separate baseline refit. The placebo uses the first A onset bin starting
in the following three-minute window including its left edge. This
uses future information and serves only as a diagnostic.

| Check | Sessions | Windows | Hits / cues | Baseline Brier | With cue | Always double | Future A |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary | 5 | 108 | 1/4 | .235254 | .236236 | .273693 | .236748 |
| End −1 min | 5 | 116 | 1/4 | .174422 | .175073 | .198186 | .174703 |
| End +1 min | 5 | 100 | 1/4 | .248272 | .249411 | .292099 | .250477 |
| Allow starts before end | 7 | 136 | 1/5 | .219755 | .221426 | .267125 | .219719 |
| Baseline pseudo-ends | 53 | 1289 | 8/34 | .196417 | .195383 | .207644 | .197459 |

Lower is better. Refit after omitting each experiment. Primary Brier
loss increased by .00048–.00254. The slight baseline-control gain reversed
when removing group 4 or 7. Control pseudo-ends are UTC half-hours
with full baseline coverage, including pairs in the 2005 trio.
The independent recount agreed on the eligible sessions, windows,
cues and hits at all three boundaries. A second fit by iterative
weighted least squares reproduced every window loss within 1e−8.
Shared recovery and habitat could induce correlated timing. At least six more eligible sessions and one additional positive are needed. Seek additional paired sessions with reliable end
times, full post-session observations and known exposure histories.

| Held-out group | Windows | Baseline | With cue |
|---|---:|---:|---:|
| 2 | 31 | .057610 | .060630 |
| 3 | 16 | .216483 | .216437 |
| 4 | 41 | .203730 | .203738 |
| 5 | 20 | .463194 | .464141 |

## Timing and retrospective selection

Time zero is a boundary reconstructed from the archive. Confirming
a reset of a running exposure field may require seeing the next
minute. The first B decision can precede completion of the other
tag's straddling minute. Requiring twenty complete observed minutes
also selects retrospectively. The first A mark itself always comes
from a completed bin when used as a cue.

A post hoc check drops all decisions in the first 60 s without
reassigning cues, then refits. All four cues and one hit remain
(98 windows, 22 positive). Loss rises from .243649 to .245456.
These are conditional forecasts, with no inference about the exact
time of the last received pulse. The baseline segments can contain
incidental noise, including [sonar documented for the 2005 trio](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/6760/SaanaIsojunnoPhDThesis.pdf?sequence=3#page=143).

## Reproduction and credits

Use the two original files outside the repository. The reader checks
SHA-256 before parsing and uses UTC bin starts at 0.1 s precision.
No source code from the data providers is executed.

- [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Saana
  Isojunno (2020), University of St Andrews, CC BY 4.0, 2005 and 3S
  field teams. [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd),
  SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  Minute depths, buzzes, strokes, levels, session labels and active
  schedules from `mtab` and `etab`. See [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
  and [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
  for recording-time checks.
- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim,
  Frans-Peter A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann
  and Patrick J. O. Miller, [Distance matters to sperm whales](https://doi.org/10.1016/j.marpolbul.2025.117742)
  (2025), 3S-2019-OPS field teams. [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata),
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  The study team identified wearers and annotated buzz starts. We use
  minute depths, buzz flags, strokes, levels and the baseline mask.
  [Field mapping](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R#L1-L23)
  and [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
  by @vezmenov for selection and clocks. The article is CC BY 4.0.
  A separate file license is unconfirmed. No original data included.

From the repository root, set `D` to the external directory holding
both files. Tested with Python 3.14.7, NumPy 2.5.5, pandas 3.1.2,
xarray 2026.12.0 and rdata 1.1.0.

```sh
python3 -I experiments/sonar-restart/restart.py \
  "$D/Manuscript_mtab_etab.Rd" "$D/Supplementary_data.Rdata" --details
python3 -I experiments/sonar-restart/check.py \
  "$D/Manuscript_mtab_etab.Rd" "$D/Supplementary_data.Rdata"
```

[Analysis](../../experiments/sonar-restart/restart.py) prints case locators, omissions and controls.
[Check](../../experiments/sonar-restart/check.py) reconstructs the schedule overlaps and
response windows and verifies the losses by a second solver on the
same predictors. This is a calculation check on reused recordings.
