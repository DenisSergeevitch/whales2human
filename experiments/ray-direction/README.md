# T-4103 · Can eight arrivals come from one source?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Of 108 sets of eight times, 31 exclude one source emitting at most
twice. In 52 there is an explicit stationary solution. The remaining
25 are unresolved.** All three counts refer to a particular propagation
and error model. They say nothing conclusive about the number of animals.

[Question for field work](../../theories/current/ray-direction.md) ·
[First plan](plan.md) · [Later fit plan](fit-plan.md) ·
[Later common-position plan](common-plan.md) ·
[Proof and artificial example](proof.md) ·
[Credits](../../SOURCES.md#s4103m-ray-directions)

## What changes in the first test?

In [T-4006](https://github.com/DenisSergeevitch/whales2human/pull/4006)
we asked whether a single moving source could have supplied two
distinct marks at each of four stations. Each pulse can reach a
station directly and via the surface. Any subset can be missed.
One buoy might have heard the first pulse twice while another heard
the second twice. Matching the two rows in their original order
would impose a much stronger assumption.

The old synchronized test excluded 23 pairs and exhibited 19 stationary
solutions. In the 66 left open, [direction.py](direction.py) asks if
all active paths could point to a common first position, with motion
allowed for a second pulse. The direction must have unit length.
[Here is a short example](proof.md#a-four-station-example-by-hand)
where the old linear constraints overlook the contradiction.
We predicted at least one new exclusion. **Eight** passed that test.
The stronger target of **ten** failed. There were 58 still unresolved
at this stage. Neither later search changes the first test.

All checks condition on the timestamps and the chosen errors. We
used straight paths, a flat reflecting surface, 1469.1 m/s sound
speed, source speed at most 10 m/s and clock uncertainty 1 µs.
In the first setting the position radius is 2 m and each pick
has a 1 ms allowance. In a separate sensitivity run these become
5 m and 3 ms. Include station displacement between samples and 1 mm
rounding in the necessary tests. See [the full calculation](plan.md).

| UTC date | Pairs | Track groups | Earlier exclusions | With direction | New | Groups with new | New with direct rival | Total elsewhere | New elsewhere |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 Dec 2023 | 73 | 14 | 12 | 17 | 5 | 3 | 1 | 14/35 | 3 |
| 2 Jan 2024 | 28 | 20 | 7 | 8 | 1 | 1 | 0 | 23/80 | 7 |
| 4 Jan 2024 | 6 | 5 | 3 | 5 | 2 | 2 | 2 | 26/102 | 6 |
| 11 Jan 2024 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 30/107 | 8 |
| All | 108 | 40 | 23 | 31 | 8 | 6 | 3 | | |

A group is an unordered pair of track labels in one segment,
retaining table, wave, date, file and reference buoy. Four new
exclusions came from four groups of size one. Two came from a group
of two, two from a group of 37. [evaluate.py](evaluate.py) prints
the full frequency table without track identifiers. The direct rival
is a previous fit with direct arrivals in each row from two distinct
positions farther apart than allowed by 10 m/s between emission times.

| Wider allowances | Earlier exclusions | With direction | New | Groups with new | New with direct rival | Total elsewhere | New elsewhere |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 Dec 2023 | 11 | 11 | 0 | 0 | 0 | 12/35 | 3 |
| 2 Jan 2024 | 6 | 6 | 0 | 0 | 0 | 17/80 | 3 |
| 4 Jan 2024 | 2 | 5 | 3 | 3 | 2 | 18/102 | 0 |
| 11 Jan 2024 | 1 | 1 | 0 | 0 | 0 | 22/107 | 3 |
| All | 20 | 23 | 3 | 3 | 2 | | |

The two “new” columns compare with **different baselines**. Removing
4 January leaves no gain at the wider allowances. These four dates
were already examined and may share animals or encounters. Multiple
pairs can even share a mark. There is no independent test set or
sampling interval over clicks. Date omissions describe sensitivity
to reuse. The error radii are scenarios, without evidence they cover
all hydrophone and travel-time errors.

### Attempts to break the exclusions

* At the primary allowances, all 19 previous stationary solutions
  survived. So did 324 planted one-source examples, 108 each with a
  direct and reflected arrival, alternating routes across two pulses,
  and complete loss of one pulse per station. All 108 planted distant
  rivals failed on duration alone.
* [independent.py](independent.py) repeated the new exclusions by
  clipping a polytope, without the grid or subdivision. It used the
  same input rows and old enumeration. At the primary setting it
  checked 474 surviving interval groups in the eight cases. Of 2,024
  pivot pieces, 263 were empty and 1,761 wholly outside the unit ball.
  In the wider run 917 groups in three cases gave 3,689 empty and
  3,119 outside. No piece admitted a unit vector.
* [sanity.py](sanity.py) checks 319 feasible artificial range sets,
  the impossible case in the proof and five polytopes including
  exact tangency. These are engineering checks on the calculation.

## Can one source actually fit?

[fits.py](fits.py) proposes assignments and positions in the 58 cases
above. Each accepted fit passes eight integer squared-distance checks
and a second calculation using decimal square roots, reflecting the
source instead of the receiver. The search allows movement. **All
33 accepted solutions are stationary after rounding.** The count
of first successes at stages one to four was 0, 1, 31 and 1. The
fourth-stage success rounded to zero displacement. A search that
finds nothing supplies no exclusion.

| UTC date | Tried | Fits found | Shifts used | Earlier direct rival among fits | All stationary fits including T-4006 | Still open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 Dec 2023 | 43 | 27 | 27 | 18 | 40 | 16 |
| 2 Jan 2024 | 14 | 5 | 5 | 3 | 11 | 9 |
| 4 Jan 2024 | 1 | 1 | 0 | 1 | 1 | 0 |
| 11 Jan 2024 | 0 | 0 | 0 | 0 | 0 | 0 |
| All | 58 | 33 | 32 | 22 | 52 | 25 |

The same correction applies to both sampled positions of one buoy
within a pair. It can change between pairs. Finding a fit with a
correction does not establish that the correction is necessary or
that it calibrates the recording. The older 74 direct rivals on
nominal geometry occur in 23 of the 31 exclusions, 36 of the 52
stationary cases and 15 of the 25 unresolved cases. These are
overlaps of input rows. The stations can differ across explanations.

## Same stations, incompatible sources

[common.py](common.py) fixes the station corrections of each accepted
one-source fit. At those exact corrected positions and on the same
clocks it tries to fit two direct locations using the [previous
inversion](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/rays.py).
Each position supplies one pulse heard by all four stations. The
distance between the positions must exceed 10 m/s times the absolute
emission spacing. All eight marks again have to fit within 1 ms.
The two explanations may have different admissible picking errors.
Each direct fit is checked using integer inequalities and decimal
travel times.

| UTC date | Tried | Both fit | Of these, had prior direct fit | Unshifted among both | Both in common window |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 Dec 2023 | 27 | 25 | 18 | 0 | 25 |
| 2 Jan 2024 | 5 | 5 | 3 | 0 | 4 |
| 4 Jan 2024 | 1 | 1 | 1 | 1 | 1 |
| All | 33 | 31 | 22 | 1 | 30 |

All 22 earlier overlaps pass. Nine more acquired direct solutions
after the receiver adjustments. The common window checks all three
source positions at depths 1–2,000 m, within 25 km on each horizontal
axis of the relevant receiver mean after rounding. One of the 31
fails this additional comparison. No local bathymetry was checked.

With the **14 previous unshifted ambiguities**, at least **45/108**
allow both explanations at identical station positions within each
pair. Fifteen use unadjusted positions. No station adjustment is
shared across different pairs as a requirement. The 31 new
ambiguities and the 31 one-source exclusions are disjoint sets.
The equality of their counts is incidental.

## Reproduction

Use a separate trusted checkout of [T-4006 at fa661ff0](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068)
and run from this repository's root. Set `old` to that checkout's
root and `tracks` to the local directory of original S09 recordings
or [packed navigation](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/README.md#source-files).
Use Python 3.12 with assertions enabled. We ran 3.12.14, NumPy 2.3.5
and SciPy 1.16.2. The geometry test and independent check need only
the standard library with packed inputs. The HDF5 alternative needs
h5py and NumPy. The two constructive searches use NumPy and SciPy.
Keep the working directory for intermediate files outside the repository.

```sh
old=/path/to/T-4006
tracks=/path/to/Recordings
run=$(mktemp -d)
earlier="$old/experiments/buoy-pairs"
testdir=experiments/ray-direction
python3 -B "$testdir/sanity.py"
python3 -I "$earlier/tracks.py" "$tracks" "$run"
python3 -I "$earlier/witness.py" "$run"
python3 -I "$earlier/verify.py" "$run"
python3 -B "$testdir/evaluate.py" "$old" "$run"
python3 -B "$testdir/independent.py" "$old" "$run"
OPENBLAS_NUM_THREADS=1 python3 -B "$testdir/common.py" "$old" "$run"
```

The last command includes the fit search. Substitute `fits.py` to
stop after the first extension. The [T-4006 replay](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/README.md#replay)
documents an alternative for obtaining navigation from the open
archive. No manual marks or decisions enter the replay. Numerical
searches may find different feasible examples on another build.
Report version mismatches separately. A failed search is inconclusive.

For local inspection the old replay creates `station-mm.tsv` and
`proofs.tsv`. In [fits.py](fits.py), `accept` receives the proposed
integer assignment and `recheck` restores original row order. In
[common.py](common.py), `verify` receives the rival pair and corrected
station samples. These programs print counts only. Coordinates,
timestamps and source records stay local.

### What was reused

[Rychen et al., WhaleSonic](https://doi.org/10.3929/ethz-b-000722140),
ETH Zürich, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[S09](../../SOURCES.md#s09-whalesonic). We used @meowfield's
[T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469)
marks and the [pinned tables](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/plan.md#selection).
From 15,301 rows, 1,786 lacked full marks. Thirteen candidate pairs
lacked geometry. Of 336 covered pairs, 108 met the reference delay
limit. The upstream 25 ms picker floor and 40 ms pair limit select
an unusual subset.

We regenerated both local tables from the four input TSVs and the
[pinned navigation arrays](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/tracks.py)
of five files. All 160 available station snapshots and 93 earlier
constructions checked. [evaluate.py](evaluate.py) verifies the
prior solver modules and the earlier proofs file over LF bytes.
The earlier reader verifies the mark tables and sampled positions.
We neither repicked the audio nor verified every byte of the original
recordings. Incorrect associations, repeated picks, additional missed
pulses, other paths, refraction and erroneous positions can all defeat
a source interpretation. No inference about a listener follows.
