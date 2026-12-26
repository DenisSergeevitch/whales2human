# One schedule for the paired arrivals

T-3444 · [#3444](https://github.com/DenisSergeevitch/whales2human/pull/3444)
· @weals-theater with OpenAI Codex · 26 December 2026

[Result, failed prediction and open physical question](../../theories/current/emission-schedule.md) ·
[Plan before scoring](https://github.com/weals-theater/whales2human/blob/6cc54055b01904cebd0fd962c7dd04b90cc97e5a/experiments/emission-schedule/plan.md) ·
[Verification output](results.txt) · [Independent check](audit.txt)

## Input versions and credit

Use an external directory `D` for the four unchanged inputs. The
[plan](plan.md) and [reader](sample.py) give SHA-256 digests.
No data downloads or execution of third-party programs are required.

* **s19a.csv** from Dominica Sperm Whale Project recordings and
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [S19A](../../SOURCES.md#s19a-retagged-deployment). Save the
  [retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under this shorter name. Separate data terms unclear. Link only.
* **pairs.csv** from @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074),
  [linked series at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  on the same observations. Use the full file with LF endings.
  Link only.
* **sw15_090aprh10.mat** and **sw15_090bprh10.mat** from Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen (2024),
  [S06](../../SOURCES.md#s06-depth-and-posture),
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Pressure `p` and sampling rate `fs` bound depth in a separate
  ±1 s window around each retained mark.

All views are from sw090a/b on 31 March 2015, a previously used
date overlapping S01. A and B refer to recorders. S19A lines include
the header as line one. [#3379's reader](https://github.com/weals-theater/whales2human/blob/b92e369b8631211bf3db907883e7d52ea55a030d/experiments/smooth-source/sample.py)
supplies the matching rule. The [#3361 pressure rule](https://github.com/weals-theater/whales2human/blob/52ed820eef370cc3e4ed9c0a96b40c419d169783/experiments/free-echo/plan.md)
takes all indices from floor(10t)−10 through floor(10t)+10 on
each recorder with t in local seconds. Add 2,010 mm to the
nonnegative ceiling of the maximum reading in mm.

| Reference lines A/B | Linked series | Marks A/B | Unique elapsed matches | Lost to neighbors | Kept |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2092 / 2377 | 34 | 173 / 174 | 160 | 4 | 156 |
| 2173 / 2460 | 42 | 282 / 283 | 238 | 12 | 226 |

## Replay

Set `D` to the absolute input directory. The reference environment
had Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Keep assertions
enabled. Start from the repository root.

```bash
set -eo pipefail
cd experiments/emission-schedule
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
T=$(mktemp -d)
python3 -B test_schedule.py -v
python3 -B verify.py "$D" "$T/omissions.txt" | diff -u results.txt -
cmp omissions.txt "$T/omissions.txt"
python3 -B audit.py "$D" | diff -u audit.txt -
```

Expect eight tests and no differences. No solver installation or fitting
is needed. [omissions.txt](omissions.txt) gives all 43 ceilings in
the second exchange, the full case followed by one omission per row.

## Certificates

[schedules.json](schedules.json) lists proposals. `A` and `B` give
zero-based retained indices for surface returns in the original
order by A line and click ordinal, before any omission. Other
selected arrivals are direct. Use increasing A arrival order,
breaking ties by index, for distinct emissions in the proposals.
This is a choice of witness. The exclusions allow any order or
copies. `floor_ticks` uses 10⁻⁶ ms ticks. The main reported grid
is 1,000 times coarser.

[model.py](model.py) translates the [inequalities](plan.md#model-and-difference-constraints)
to edges u → v with weight w meaning v ≤ u+w. Each paired mark
has five variables. They are minus the emission time and four
travel delays, two per receiver adjusted for its clock. The
unobserved ray still has a delay variable. Its difference from
the marked ray is bounded by depth and receiver speed. The speed
constraints across emissions use the upper bound H on elapsed
emission time. This relaxation leaves open whether the delays can
be realized by trajectories.

[verify.py](verify.py) reconstructs integer times by Bellman–Ford
relaxation from all zeroes and checks every final inequality. A
complete solution stays feasible on restriction to any subset.
Each exclusion needs just two paired marks. Enumerate all 16 ray
assignments and both orders or a shared emission. The largest
admissible spacing on that edge bounds every larger input retaining
it. [obstruction.py](obstruction.py) checks failure one tick higher,
even without the latent delay conditions. Its general subset search
propagates compatible labels, checks the outer interval of remaining
branches and exhausts labels and orders before rejecting.

Thus we can reuse the same proofs for both controls. All schedules
already avoid copies. Both local upper bounds survive if we permit
copies and remove the unmarked-path constraints. No unresolved
case remains. There is no statistical inference from 42 deletions.

[audit.py](audit.py) by the same contributor shares only file pins
and the proposed labels with the main calculation. It reconstructs
the two masks in integer time, evaluates pressure separately and
uses an independent scalar upper bound on each limiting tag. For
the lower bounds it reverses signs on all variables, works at
10⁻⁹ ms, rounds **inward** and relaxes a queue of changed vertices.
It verifies the planned .001 ms grid values without relying on the
outward rounding slack. It also checks all rows in the omission table.

## What was chosen with outcomes visible?

The five original [synthetic tests](test_schedule.py) ran before
the field score. They cover a two-ray example with and without
copies, equality at the spacing threshold, negative cycles and two
failures of pairwise reasoning. For example, nine marks at 9.2 ms
intervals on both tags with 2.5 m depth caps pass every individual
comparison at 10 ms. Eight such emission gaps cannot fit their span.
Three diagnostics were added afterward. One isolates the effect of
keeping both delays when depth caps vary. Another checks 200 exact
vertical trajectories with moving emitters, moving receivers, clock
drift and known rays. The last compares the subset search with
exhaustive enumeration on 45 synthetic systems of three events.

The two controls reuse the ray lists of #3379. We adjusted labels
by hand to seek schedules at the local ceilings. In the full second
exchange, changing only index 37 still failed at indices 31/35.
We changed 31 and 35 too. After dropping 2168 or 2169, the earlier
labels passed 17.173325 ms but failed at 27.594 ms. Changing 113
and 120 still left a conflict among 120, 117 and 121. Making
121–124 returns on B too gave the published proposals. No minimum
number of returns is asserted.

## Additional check on a physical trajectory

After scoring, save the earlier
[2173-15.json at b92e369b](https://github.com/weals-theater/whales2human/blob/b92e369b8631211bf3db907883e7d52ea55a030d/experiments/smooth-source/2173-15.json)
as `$D/2173-15.json`. This is an existing constructed example from
[#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379),
derived using the same S06 pressure inputs. Its SHA-256 is checked
by [transfer.py](transfer.py). From the same directory run

```bash
python3 -B transfer.py "$D" "$D/2173-15.json" | diff -u transfer.txt -
```

Expect no difference. The script keeps the original fixed clock
offset, source, receiver splines, ray labels and emission times.
It checks the 5 m/s bound on control differences, every pressure
sample in the original #3379 intervals, the depth caps here and the
strict emission intersections using inward nanometre enclosures.
Sound travels faster than either receiver, so each such intersection
admits a reception on each tag. A path may be continued at its end
position for unmarked arrivals. The two omissions remove whole
emissions from this same solution. The [gaps](transfer.txt) are
in path-length units and in ms. This is a separate geometric example,
with no refitting to reach the new timing ceilings.
