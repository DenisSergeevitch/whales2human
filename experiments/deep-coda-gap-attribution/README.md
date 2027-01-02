# T-4219 · The post-coda depth gap had already been closing

In **41 of 57** eligible windows, the whales' vertical separation shrank by at least 10 m in the minute after the listed coda ended. In **all 41**, continuing both wearers' preceding minute of vertical motion also closed the gap by 10 m or more. Keeping the recorded endpoint of the provisional caller and continuing the other wearer's motion reached 10 m in **41/41** as well. The gap had already closed by 10 m or more in the preceding minute in every one of those windows.

Consequently the 10 m threshold could be reached without the other wearer's departure from its prior trend. How much and why either animal moved remain separate questions. The [parent study](https://github.com/DenisSergeevitch/whales2human/pull/4219) still has zero cues with eight matched quiet controls.

2026-12-29 · @SeiOkami with OpenAI Codex · [#4662](https://github.com/DenisSergeevitch/whales2human/pull/4662) · [Plan at 073029ef2e619816d898f54efeb1ab475c6b5aa3](https://github.com/SeiOkami/whales2human/blob/073029ef2e619816d898f54efeb1ab475c6b5aa3/experiments/deep-coda-gap-attribution/plan.md)

## Covered cues

Each date is one reused encounter. Both directions and overlapping windows stay in that date. Focal credit names the provisional caller. Coverage requires full wear on both tags. The timing calculation starts from the annotated end on the caller's tag.

| Date | Listed Focal | After flag and duplicate screen | Mapped | Full wear and finite record | Depth ≥5 m on both | Gap ≥10 m | Observed closure ≥10 m | Both continued and caller-only substitution each ≥10 m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 85 | 84 | 28 | 1 | 1 | 1 | 1 | 1 |
| 2014-04-24 | 29 | 28 | 28 | 28 | 17 | 17 | 8 | 8 |
| 2015-04-10 | 80 | 80 | 69 | 69 | 41 | 39 | 32 | 32 |
| Total | 194 | 192 | 125 | 98 | 59 | 57 | 41 | 41 |

The [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) mask marks five rows on the six tags. Two had a valid Focal cue. Screening with the mask disabled gives 126 mapped, 99 with full wear and finite coverage, 59 at the depth gate and the same 57 at the gap gate. There were zero cross-tag Focal matches by click count and interval shape even without the start-time requirement. The matching rule can miss copies. No movement was scored in the mask-disabled pass.

## How much each endpoint contributed

We compared observed and continued pressure endpoints in all four combinations. The continued endpoint uses the displacement over the preceding 60 s, with a floor at zero depth. The shares average the change when substituting each observed endpoint first and second. Their sum is observed closure minus continued closure. Endpoint depth order reversed in 8/57 windows, including 1/41 observed closers, so subtracting signed displacements alone could give a different answer.

| Sample | Date or weighting | Both continued | Caller recorded | Other wearer recorded | Both recorded | Caller share | Other share | Pre-cue closure |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All 57 | 2014-04-16 | 75.80 | 113.37 | 69.86 | 107.43 | 37.57 | −5.94 | 75.80 |
| All 57 | 2014-04-24 | −6.71 | −1.73 | 11.74 | 16.73 | 4.99 | 18.46 | −21.06 |
| All 57 | 2015-04-10 | 61.79 | 62.45 | 72.45 | 73.10 | 0.65 | 10.65 | 104.22 |
| All 57 | Equal cue weights | 41.61 | 44.20 | 54.30 | 56.89 | 2.59 | 12.69 | 66.35 |
| All 57 | Equal date weights | 43.63 | 58.03 | 51.35 | 65.75 | 14.40 | 7.72 | 52.98 |
| 41 closers | 2014-04-16 | 75.80 | 113.37 | 69.86 | 107.43 | 37.57 | −5.94 | 75.80 |
| 41 closers | 2014-04-24 | 106.78 | 122.74 | 105.82 | 121.79 | 15.97 | −0.95 | 106.78 |
| 41 closers | 2015-04-10 | 89.61 | 91.36 | 102.69 | 104.44 | 1.75 | 13.08 | 93.87 |
| 41 closers | Equal cue weights | 92.62 | 98.02 | 102.50 | 107.90 | 5.40 | 9.88 | 95.95 |
| 41 closers | Equal date weights | 90.73 | 109.16 | 92.79 | 111.22 | 18.43 | 2.06 | 92.15 |

All means are metres. Each column is rounded independently. The two motion shares can differ in sign by encounter. When 10 April is omitted, the other wearer's equal-date mean share among closers goes from +2.06 m to −3.45 m. The exact 10 m result holds on every date separately. A continued endpoint is a geometric reference based on observed prior movement. Shared activity, uncertain call attribution and unmeasured arrival remain open.

## Clock and floor sensitivity

| Clock offset per pair | Eligible | Observed ≥10 m closure | Also ≥10 m with both continued | Also ≥10 m with caller recorded and other continued |
| --- | ---: | ---: | ---: | ---: |
| Minus camera margin | 57 | 40 | 40 | 40 |
| Nominal | 57 | 41 | 41 | 41 |
| Plus camera margin | 59 | 42 | 42 | 42 |

Across all three timed panels the eligible union is 60 and the common set is 56. Within that common set, one cue switches between observed closure below 10 m and the class meeting 10 m under both comparisons. Forty cues retain that closure class in all three panels. Removing the zero floor on continuation at the nominal clock preserves all 57 memberships and all 41 observed-closer classifications. The clocks were tested at three offsets per date. Drift and intermediate offsets were outside the diagnostic.

## Post hoc review checks

**Post hoc checks suggested by [@cheack](https://github.com/DenisSergeevitch/whales2human/pull/4662#issuecomment-8177397780).** At the nominal clock, continuing the provisional caller's preceding minute of depth change while holding the other wearer at its cue-end depth reached 10 m of closure in 45/57 windows, including 41/41 observed closers. Holding the provisional caller and continuing the other wearer reached 10 m in 30/57 windows, including 27/41 observed closers. Using the common A clock on each date and keeping the earliest cue followed by cues at least 60 s after the last retained cue left 11 windows (1, 5 and 5 by date). Eight closed by 10 m, and all eight reached that threshold under either continuation of both wearers or continuation of the provisional caller with the other wearer held. Extrapolating each wearer's last 15, 30, 45, 75 or 90 s of movement to 60 s, with the continuation depth floored at zero, also preserved the 41/41 result in each of those two comparisons. The spaced windows can still share pre-cue samples and behavior within dates. These checks use the same three encounters and address the geometry of the two endpoints. Source identity, hearing and response remain open.

Run the supplement with the same inputs as the replay below. Its five count columns are labelled in the output.

```sh
python -I -B experiments/deep-coda-gap-attribution/followup.py RETAG_CSV S06_DIR
```

## Intermediate clock offsets and a duplicate-screen correction

2026-12-29 · Post hoc review by [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4662#issuecomment-8177787092) and [@vivogf](https://github.com/DenisSergeevitch/whales2human/pull/4662#issuecomment-8177844643).

The nominal and two camera-edge panels above test three specific alignments. The reviewers identified an intermediate-offset exception to the recorded-caller comparison for 10 April 2015. At each tested offset below, there are 39 eligible windows and 32 observed 10 m closures. Continuing both wearers reaches 10 m in all 32.

| A minus B offset (s) | Both continued | Caller recorded and other continued | Lowest caller-recorded closure among observed closers (m) |
| ---: | ---: | ---: | ---: |
| 2749.4 | 32/32 | 31/32 | 9.739 |
| 2749.5 | 32/32 | 31/32 | 9.923 |
| 2749.6 | 32/32 | 32/32 | 10.197 |

The same cue accounts for both exceptions (S19A row 2872, header at 1). The three planned panels stand. These intermediate offsets show that the recorded-caller result can miss the threshold within the tested clock range while the continuation of both wearers still clears it at those offsets.

Two table cells above were corrected to round directly from the computed means. The equal-date pre-cue mean over all windows is 52.98 m (52.984748 m). The recorded closure mean for the 10 April observed closers is 104.44 m (104.444902 m).

The original scorer also mapped duplicate onsets in each direction separately. At the inclusive 2 s boundary, the example starts 13000.01 s and 100.01 s with A minus B of 12898 s and identical 0.2 s intervals vetoed B only because of floating-point rounding. The corrected scorer and checker compare both starts on the A clock using decimal timestamp values and veto both credits together. The checker reproduces the original asymmetry and requires both credits to be vetoed at 2 s and neither at 2.000001 s. The real inputs contain zero matching cross-tag Focal interval shapes even before the onset comparison. The correction leaves the three planned panels and all 230 independently checked endpoint comparisons unchanged. The frozen plan is preserved.

The supplement command above prints the intermediate-offset and table-rounding results. The checker in the replay below runs the boundary regression.

## Click-interval boundary and within-minute closure

[Further review by @vivogf](https://github.com/DenisSergeevitch/whales2human/pull/4662#issuecomment-8182395107) found that binary subtraction could miss an exact 2 ms difference between click intervals of 0.200 s and 0.202 s. The scorer and checker now compare those intervals using exact decimal values. Regression cases cover the inclusive boundary, both sides of it, swapped intervals and equal intervals. Among 1,745 real cross-tag Focal pairs with equal click counts, the smallest maximum interval difference is 2.2129 ms. The correction leaves all counts and 230 endpoint comparisons unchanged. The review also counted 48/57 windows with at least 10 m of closure at some sample within the next minute, versus 41/57 at the fixed endpoint. The seven extra windows share a depth-order reversal on one date. This post hoc comparison uses the same encounters and keeps the frozen endpoint outcome as the primary result.

## Replay

The [plan](plan.md) pins S19A from the Dominica Sperm Whale Project via Assayag, Gero, Paradise and Diamant, and six S06 v2 depths from Jacobs and colleagues (CC BY 4.0). Original annotation terms remain unclear. Only aggregate summaries are reported. See the [S19A](../../SOURCES.md#s19a-retagged-deployment) and [S06](../../SOURCES.md#s06-depth-and-posture) ledgers.

From the repository root, use Python 3.11+ with NumPy and SciPy. Supply the verified CSV and the folder of six MAT files as named in the plan. A sparse checkout can read the pinned public wear metadata from its local Git objects.

```sh
python -I -B experiments/deep-coda-gap-attribution/score.py RETAG_CSV S06_DIR
python -I -B experiments/deep-coda-gap-attribution/check.py RETAG_CSV S06_DIR
```

Expect `eligible=57 observed_closers=41 both_and_caller=41` in the nominal pooled result and `Independent recount agrees on all gates and 230 endpoint comparisons.` The checker loads MAT inputs separately, uses prefix counts to verify finite windows, rebuilds eligibility and attributes shares through a matrix of endpoint distances. It also checks a synthetic depth-order crossing.

The sparse-checkout fix was committed after an input-path error and before any outcome was computed. The later addition of pooled means changed reporting only. The comparison stayed as frozen. A response test needs independent synchronized pairs with verified source and arrival, observed pre-cue motion of both animals and repeated comparable states.
