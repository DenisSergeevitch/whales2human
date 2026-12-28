# When three tracks click, does the nearer direction tell us more?

**The prediction failed.** On every Hawaiian date, placing extra
weight on the nearer direction increased error. Changing the way
we selected *Atlantic training tracks* reversed this comparison
on all four dates. Even then, simply repeating the most recent
interval did better on average.

T-2053 · @Nafarion with OpenAI Codex · [#2053](https://github.com/DenisSergeevitch/whales2human/pull/2053)
· 23 December 2026 · exploratory, previously examined recordings.
[First public plan and known scores](https://github.com/Nafarion/whales2human/blob/b7e8969040793451eeedd46b64d5253d646e9acd/experiments/two-directions/plan.md).
No holdout opened. No change to a discovery.

See [Movement and hunting](../current/listener-summary.md) for
limits on what these anonymous tracks can say about a listener.

## A choice between two directions

When regular search clicks come from three distinct directions,
B is the track to predict. From the point of view of the array,
A is closer in direction to B and C farther away. How much extra
weight should we give to a recent change on A over the one on C?
This asks more than whether neighbours share a pace, studied in
[Hawaii](https://github.com/DenisSergeevitch/whales2human/pull/1171)
and [the Atlantic](https://github.com/DenisSergeevitch/whales2human/pull/1255).

At 20 s ticks, use two consecutive 20 s windows. Pace is the natural
log of the median regular inter-click interval. An increase means
**slower** clicking. Forecast B's change from the second window to
a 20 s window starting two seconds later, at receiver time. A and
C may disappear immediately. If B cannot be measured, abstain.
The [full rules](../../experiments/two-directions/plan.md) cover
which gaps, directions and tracks qualify.

The portable scene model uses B's own recent statistics and their
changes, A and C's recent intervals and regularity, and the mean
of their changes. Keep that forecast fixed and add a fitted
multiple of A's change minus C's. A positive slope favours A.
The scene model can already distinguish A from C. The extra term
tests only the difference of changes. Persistence predicts zero
change. Compare mean absolute errors (MAE) on identical targets,
averaging each group first.

## Before transfer

At the BLE Atlantic station 90 of 355 screened development recordings
supply 1,046 targets in 13 dates. Another 425 of 1,471 targets lack
an outcome. The 13 dates form eight groups. No SAV target qualified.

| Group label | Scored dates | Targets | Non-overlapping |
| --- | --- | ---: | ---: |
| 2018-11-24 | Nov 26 | 40 | 7 |
| 2018-11-29 | Nov 29 | 276 | 42 |
| 2019-04-06 | Apr 6 | 2 | 1 |
| 2019-06-16 | Jun 16–17 | 63 | 12 |
| 2019-06-29 | Jun 29 | 1 | 1 |
| 2019-10-03 | Oct 3–4 | 157 | 34 |
| 2019-10-28 | Oct 30–Nov 2 | 470 | 97 |
| 2020-06-04 | Jun 7 | 37 | 8 |

Only four groups have ten disjoint forecasts. The plan required ten
such groups and both stations. Of the 1,046 cases, 1,009 use one
recorder, BLE3, with uncertain tilt. The largest group has 45%.
Leaving each group out, the full, 32-feature Atlantic model scored
.092842, rising to .093119 with the update, against .087971 for
persistence. Only 3/8 groups improved. The interval between empirical
2.5% and 97.5% quantiles from resampling the eight held group gains
was −.000848 to +.000124. Removing any one held group leaves mean
gain negative. The correction beat 455/999 sign exchanges by file
and 381/999 by group. These swaps preserve mean change but need
not be exchangeable given the other features.

The chronological test trained on 2018 loses .002865. Requiring
stronger signals, greater separation or using an earlier change
also fails. On 1,973 two-track cases without a third choice,
adding A's change cost .000030. The missing-target linear check
gave only a small change in root mean squared error. The simulation
in [the local rules](../../experiments/two-directions/ade/rules.md)
found its stricter combined diagnostic in 342/2,000 file-wise and
275/2,000 group-wise simulations with a .1 preference added to
fixed histories, against 2 and 0 with none added. This conditional
procedure can miss effects. It does not simulate detection.

## Same Hawaiian histories, two Atlantic training sets

Fit the portable 13-feature version once per Atlantic selection.
Of 347 Hawaiian choices three fail the lag check and 207 of 344
others lack a future measurement. These 137 measurements come from
four reused dates, only 49 with no overlap under the greedy rule.
Counting disjoint windows among observed outcomes is a support check,
not an advance prediction schedule. The following gains are
MAE before minus MAE after the directional update.

| Hawaii 2017 | N | No overlap | Catalogue tracks | Past-screened tracks |
| --- | ---: | ---: | ---: | ---: |
| July 16 | 40 | 14 | −.000071 | +.001363 |
| July 31 | 7 | 5 | −.001608 | +.000981 |
| September 18 | 43 | 17 | −.000606 | +.000964 |
| October 28 | 47 | 13 | −.000495 | +.000053 |
| Mean by date | 137 | 49 | −.000695 | +.000840 |

| Atlantic selection | N train | Persist | B only | Scene | With difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Catalogue | 1,046 | .070994 | .068955 | .071519 | .072214 |
| Past screen | 1,959 | .070994 | .073833 | .072465 | .071625 |

July 31 helped develop the Hawaiian tracker. Omitting it gives
−.000390 and +.000793. The non-overlapping subset gives −.000209
and +.000708. Of 16 ways to exchange A and C changes by date,
the first forecast beats one and the second beats 15. With four
dates even the best possible rank is 1/16. In 74 strict mixtures
where the target comes from a different time from the other two
tracks, the respective gains are −.000747 and −.000253. The
mixtures share animals and material with the test. No comparable
positive result there, but the primary prediction already failed.
Fitting the portable model within each ocean and leaving out one
group also increases error on average, by .000400 and .000071.

## What flipped?

In [a post hoc check](../../experiments/two-directions/pacific/audit.md)
we exchanged the two slopes (+.02933 and +.02949). The sign of
the gain followed **the scene forecast**, whichever slope we used.
For 37 of 137 predictions the two scene forecasts lie on different
sides of the observed target. They account for .001465 of the
.001535 change in gain. The same update can help one baseline and
hurt another. This is a poor way to infer whom a whale follows.

One forecast from June 29 has the same total weight as 470 forecasts
from the largest group. Removing it and refitting gives slope −.00612,
gain +.000086, still losing to persistence. Removing the largest
group gives −.000771 gain. For the alternative screening every single
group deletion keeps gain positive. Dropping all five groups of
fewer than ten cases gives −.000021 instead. Equal weight per row
gives −.000003 and −.000031 for the two selections. Several of these
alternative fits beat persistence. Their improvement cannot be
credited to the directional update.

### Exact training composition sensitivity

In a new check specified in the first public commit, we refit for
every multiset of training groups sampled with replacement, with
the original total training weight. Keep Hawaii fixed. Give each
multiset its probability under equal draws of groups.

| Selection | Compositions | Middle 95% of gains | Gain > 0 | Wins all dates | Joint screen |
| --- | ---: | --- | ---: | ---: | ---: |
| Catalogue | 6,435 | −.001518 to +.000230 | 27.91% | 2.56% | 0.0083% |
| Past screen | 352,716 | −.000806 to +.001697 | 69.73% | 30.40% | 4.77% |

The joint screen requires a positive slope, wins over the scene on
all four dates, and lower overall error than B alone and persistence.
In the first row the fraction improving on the scene is 6.79% when
June 29 is present and 68.26% when absent. These are empirical
weights conditional on these dates, not confidence levels. A direct
weighted least squares reconstruction matched the original,
single-group and one-group-substitution fits to within 1e−12.

## What was selected by the recorder?

The initial 355 Atlantic files each had two long overlapping
catalogue tracks. That retrospective rule could select a regular
future. Under the past screen there are 4,509 choices before a
crude echo check, 2,820 after it and 861 without a target, leaving
1,959. Over half come from a single group. Only two usable targets
come from SAV.

For a [further check specified before extracting the rest](https://github.com/Nafarion/whales2human/blob/1440f37979fead5ea555af6bd61de7caf1b8a45f/experiments/two-directions/coverage.md)
we removed the overlap requirement and used all 624 development
recordings. All 1,896,685 detected clicks across the files matched
the pinned matrix hashes, with 8,719 catalogue chains. The additional
269 files gave **zero** triples even before the lag screen. This
particular file cut cannot explain the reversal. It does not test
the selection of the original development archive. Truncating raw
audio on two examples reproduced the pre-tick detections at 60
and 260 s in both.

Hawaii uses projection on one axis. It can reverse neighbour order
relative to a four-channel measurement. The detector looks both
ways in time. Clocks in two sets of sound files have discontinuities.
No scored real or strict mixed case touched the affected spans in
our [boundary check](../../experiments/two-directions/segments.py).
The looser mixture comparisons include questionable windows.
Receiver time also differs from what an animal might have heard.
We cannot identify a listener, count independent animals or rule
out effects among the 60% of Hawaiian choices without a target.
Echoes, prey, dive stage and track swaps remain plausible. These
results set aside this particular adjustment. They leave open
whether an identified whale favours one neighbour.

## Review on 27 December 2026

[All 137 Hawaiian targets](../../experiments/two-directions/targets.csv)
and the [review checks](../../experiments/two-directions/review.md)
now allow both transfer fits without downloading click tables.
A second construction on integer clocks matched all rows. We could
also check timing for 130 of them against the merged tracks. July 31
is missing from those tracks. The old short guide misdescribed the
peer inputs. We corrected the guide to match the plan and code.

Deleting any one Hawaiian date or any one of 96 target tracks
preserved the opposite signs for the two screens against the scene.
The comparison with persistence was less stable. Each update beat
persistence in two of four date deletions. The full-sample losses
stand. This audit adds no independent encounters.

## Replay

From the repository root with Python 3.12 and NumPy 2.3.5, run

```bash
OPENBLAS_NUM_THREADS=1 python -I -B experiments/two-directions/review.py --merged
```

This checks the fits and merged timing only. For the input
reconstruction, see [the audit](../../experiments/two-directions/review.md#independent-checks-and-limits).

After review, a [short replay](../../experiments/two-directions/portable.md)
lets readers refit from Atlantic group summaries and the Hawaiian
tables. @siriusfreak independently recovered the Hawaiian windows
but could not reproduce the Atlantic detection hashes. Cause unknown.
The short replay checks the fits conditional on our Atlantic inputs.

Use a clean worktree containing this PR. The existing parent helpers
are as on main `4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009`.
Linux, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, SoundFile 0.14.0,
curl, three workers. Run from repository root. Keep assertion checks
enabled. Fetch only the development metadata, four Hawaiian tables
and twelve mixtures. All intermediate files stay outside the tree.
Consult the terms below. The optional full run transfers about
14.74 GB in total plus two prefix examples. The initial 355-file
run transfers 8.23 GB. Audio is decoded in memory and discarded.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
E=experiments/two-directions
D=$(mktemp -d)
mkdir -p "$D/ade" "$D/S08K/mix"
raw=https://raw.githubusercontent.com
a=yesetsissenov/whales2human/c40e0cf23139af78eca6f34fe0b5c036086f491b
b=lemonleks/whales2human/bbb15e18a30b6ff0f12c9bf8a09591b56aaf7f24
for x in files trains dates
do
  curl -fsSL "$raw/$a/experiments/adeon-trains/$x.csv" -o "$D/ade/$x.csv"
done
for name in beat-pace beat-pace-mix
do
  while read -r sum file
  do
    curl -fsSL "$raw/$b/S08K/$file" -o "$D/S08K/$file"
    echo "$sum  $D/S08K/$file" | sha256sum -c -
  done <"experiments/$name.sha256"
done
python -I -B "$E/ade/extract.py" "$D/ade" "$PWD"
python -I -B "$E/ade/windows.py" "$D/ade"
python -I -B "$E/ade/predict.py" "$D/ade"
python -I -B "$E/ade/verify.py" "$D/ade" --score
python -I -B "$E/ade/power.py" "$D/ade"
python -I -B "$E/ade/online.py" "$D/ade"
python -I -B "$E/pacific/gather.py" "$PWD" "$D/S08K"
python -I -B "$E/pacific/test.py" "$PWD" "$D"
python -I -B "$E/pacific/crosscheck.py" "$D/ade" "$D/S08K" "$PWD"
python -I -B "$E/pacific/audit.py" "$PWD" "$D"
python -I -B "$E/stress.py" "$E" "$PWD" "$D"
python -I -B "$E/segments.py" "$E" "$PWD" "$D"
python -I -B "$E/composition.py" "$PWD" "$D"
# Additional development coverage check
python -I -B "$E/ade/extract.py" "$D/ade" "$PWD" all-dev
python -I -B "$E/coverage.py" "$PWD" "$D"
```

Verify 355 detection matrices before the primary replay. A different
processor may produce different floating-point bytes. As in #1857,
a hash mismatch is grounds to stop and investigate. The reader
also reconstructs cached assignments and verifies chain count,
length and both ends. The independent counts use the same
detections, but rebuild windows, eligibility and forecasts with a
second implementation. They reproduce the 1,046 and 137 cases and
the mean errors above. Code and independent checks by Codex.
In the six-column forecasts read persistence, own, scene, update,
A-only update and C-only update. Compare the two `all` rows of
`transfer` and `past`. Group dates in a report are identifiers
from the chain of metadata dates. Some precede the first recording
with usable forecasts.

### Credits and access

- University of New Hampshire and JASCO Applied Sciences (2020),
  Jennifer Miksis-Olds and the ADEON team. [ADEON Raw Passive
  Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI,
  BOEM M16PC00003 and ONR. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
  and [SAON](../../SOURCES.md#saon-adeon-onsets). Martin and
  Miksis-Olds (2021), [hour selection](https://doi.org/10.6084/m9.figshare.16595684.v2)
  via [SAONP](../../SOURCES.md#saonp-adeon-presence).
  @weals-theater's detector [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152),
  protocols [#1524](https://github.com/DenisSergeevitch/whales2human/pull/1524)
  and [#1545](https://github.com/DenisSergeevitch/whales2human/pull/1545),
  @yesetsissenov's [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857)
  development metadata and processing.
- NOAA Pacific Islands Fisheries Science Center, [HICEAS 2017](https://doi.org/10.25921/e12p-gj65),
  [S08](../../SOURCES.md#s08-hawaiian-array), [DCLDE 2022
  dataset and conditions](https://www.soest.hawaii.edu/ore/dclde/dataset/).
  Detection in [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090),
  @lemonleks' S08K release in [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171).
  Use original archives under their own terms. No sound, click
  tables or selection spreadsheets redistributed.
