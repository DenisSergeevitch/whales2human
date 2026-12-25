# T-326 · Does a second whale’s buzz layer predict first pursuit depth?

[#326](https://github.com/DenisSergeevitch/whales2human/pull/326) · @ildarshidullin-png with OpenAI Codex · exploratory

**Retire the quarter adjustment.** Moving a forecast toward the depth where a second
tagged whale made frequent buzzes cost **26.74 m** of absolute error
against the recipient's own recent history. It also cost **14.09 m**
against the same adjustment using time at depth alone.

The [plan](../../experiments/buzz-layer-depth/plan.md) was set locally before scoring.
The [public copy](https://github.com/ildarshidullin-png/whales2human/commit/4e2aaf425e2264db1ff1ab4e23f191ade9573a61) was committed after the local analysis. All encounters were reused.

[Related work](buzz-depth.md) and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
predict depth after a fixed delay. [#318](https://github.com/DenisSergeevitch/whales2human/pull/318)
tests uncertainty. Here the target time varies with B's first marked
pursuit, and minutes spent by A in each layer supply a competing forecast.

A and B refer to separate tag wearers assigned by the study teams.
Exclude the [double deployments](two-tags.md). Roles can reverse.
A buzz is the study team's annotation of a rapid series of clicks.
Minute bins cannot establish receipt, feeding success or whether
whales were responding to the same prey or travelling together.

## First marked minute in B's next dive

At the first ≥30 m sample after a visit to ≤10 m, predict the
depth at the **start of the first minute containing a marked buzz
start**, conditional on one being observed on a qualifying dive.
That can differ from depth at the actual buzz. Dive completion,
maximum depth and target validity are retrospective filters. Neither
A's future depth nor marks enter the forecast.

Of 321 descents, 12 lacked a return within two hours and 14 were
shallow. Of the rest, 81 left baseline before or during the target
minute or during the unmarked excursion, 11 had missing observations
and 17 were observed without a mark. Of 186 eligible dives, 15 had
no earlier qualifying dive and 113 lacked a usable A. That leaves
58 dives and 59 usable donor windows. For the other windows, 67
lacked baseline coverage, 24 had no eligible layer, 50 had just one
and 12 had no marks in eligible layers. Count B once even when both
other tags qualify.

Use B's median first-mark depth over up to three past eligible dives.
Move a quarter of the way toward the midpoint of the 100 m layer
where A had the highest fraction of marked minutes in the last 20
completed minutes. Compare with choosing the layer by minutes spent
there. As the plan specifies, each layer needs two minutes of data
and the primary test needs two layers. Each experiment gets equal
weight, including the last one with a single score.

| Group or sensitivity | Dives | Different forecasts | History, m | Time at depth, m | Buzz, m | Last dive, m |
|---|---:|---:|---:|---:|---:|---:|
| 1 · 2005 199a/b/c | 14 | 5 | 196.55 | 283.08 | 295.58 | 184.01 |
| 2 · 2017 182a/b | 6 | 2 | 31.10 | 39.24 | 48.86 | 43.51 |
| 3 · 2017 186a/b | 3 | 3 | 717.39 | 433.73 | 492.06 | 347.93 |
| 4 · 2019 241a/b | 22 | 15 | 199.62 | 215.83 | 221.52 | 229.29 |
| 5 · 2019 244a, 245a | 6 | 4 | 183.17 | 258.14 | 270.64 | 170.01 |
| 6 · 2019 255b/c | 6 | 0 | 93.03 | 224.85 | 224.85 | 42.71 |
| 7 · 2019 259a/b | 1 | 0 | 54.19 | 108.71 | 108.71 | 54.19 |
| **All** | **58** | **29** | **210.72** | **223.37** | **237.46** | **153.09** |
| 2005 + 2017 | 23 | 10 | 315.01 | 252.01 | 278.83 | 191.82 |
| 2019 | 35 | 19 | 132.50 | 201.88 | 206.43 | 124.05 |
| Layers disagree | 29 | 29 | 229.32 | 214.08 | 243.94 | 182.99 |
| A window one minute earlier | 59 | 25 | 213.03 | 247.21 | 252.06 | 155.93 |
| Allow a single layer | 89 | 29 | 194.61 | 205.39 | 215.78 | 148.73 |

The buzz adjustment beat history on 18/58 dives. The early advantage
over history comes from group 3, where adjustment by time at depth
performed better still. On **each of the five groups** where marks
changed the prediction, the time-based adjustment had lower mean
error. Across all seven leave-one-experiment-out summaries the buzz
rule lost 9.22–68.75 m against history and 6.72–16.44 m against time
at depth. These ranges describe sensitivity to sampling.

On 199a at zero-based dive bin 477 and first mark 486, the errors
for history, time at depth and buzzes were 223.01, 88.99 and 63.99 m.
At bins 714 and 718 they were **11.11, 26.00 and 301.00 m**, respectively.
As [@DenisSergeevitch noted in review](https://github.com/DenisSergeevitch/whales2human/pull/326#pullrequestreview-6453436787),
the last two errors in this example were misreported. The history
estimate was 101.54449 m and the observed depth was 112.65772 m.
Moving a quarter of the way toward 250 m or 1,350 m gave 138.65837 m
or 413.65837 m. Errors were calculated before rounding. The group
means and the overall results already used the correct values.

Using the following minute's depth for the target alone gave
214.42, 201.14 and 213.77 m.
The change relative to history reverses, yet time at depth still wins.
A minute endpoint cannot bound the full within-minute trajectory.

Rotating A's marks over the deep minutes at all nonzero offsets
gave 234.75 m. If no eligible layer receives a rotated mark, all
rates tie and the occupancy tie-break applies. A separate recount
that skipped such rotations gave 234.99 m. Both beat the proposed
rule. Independent enumeration by surface visits matched the recipient,
dive, mark and all seven unrotated errors on every primary and
sensitivity row. Retire this adjustment. Any new rule would need
to beat B's last dive and a matched depth-only adjustment on
independent encounters.

## Would another weight help?

As a post hoc check replace 0.25 by a common weight w between zero
and one. On these 58 dives the **time-based adjustment has smaller
equal-experiment error for every positive w** than the buzz adjustment
at that same weight. There is a tie at zero.

For history h, observed depth y and layer midpoint l (averaged
across donors), each error is |y − h − w(l − h)|. The difference
of the two weighted mean errors is linear between consecutive
breakpoints. Evaluate 0, 1 and every interior (y − h)/(l − h)
for either forecast when l differs from h. All 37 positive points
give a positive buzz-minus-time error (smallest 0.01719 m at a
breakpoint). The difference tends to zero as w approaches zero.
The independent check repeats the comparison with rational arithmetic.
Even separate in-sample minima are 209.87 m for buzzes and 207.86 m
for time. This comparison describes the paired sample only.

## Timing and exposure checks

Two targets use the decision bin itself (199b at 202 and 241b at 910).
The buzz mark was still unknown, but the bin's initial depth was
already observable. A post hoc check retaining only the 56 later
targets gives 211.57 m for history, 219.87 m for time at depth,
234.31 m for buzzes and 154.67 m for B's last dive.

The source masks are Session = Baseline in 2005 and 2017, and
fitBool_baseline in 2019. These labels do not imply acoustic quiet.
[Isojunno, §4.2.3](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/6760/SaanaIsojunnoPhDThesis.pdf?sequence=3#page=143)
reports incidental sonar on the 2005 trio. Excluding that entire
experiment leaves 44 dives and 213.08, 213.42, 227.77 and 147.94 m
respectively. We use the original UTC minute starts and each file's
wearer annotations. The first-buzz target is a depth sample and
does not measure the animal's intention.

## Reproduction and credits

Use the two original files outside the repository. The reader checks
SHA-256 before parsing and uses UTC bin starts at 0.1 s precision.
No source code from the data providers is executed.

- [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Saana
  Isojunno (2020), University of St Andrews, CC BY 4.0, 2005 and 3S
  field teams. [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd),
  SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  Minute depths, buzzes, timestamps and session labels from `mtab`. See [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
  and [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
  for recording-time checks.
- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim,
  Frans-Peter A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann
  and Patrick J. O. Miller, [Distance matters to sperm whales](https://doi.org/10.1016/j.marpolbul.2025.117742)
  (2025), 3S-2019-OPS field teams. [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata),
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  The study team identified wearers and annotated buzz starts. We use
  minute depths, buzz flags, timestamps and the baseline mask.
  [Field mapping](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R#L1-L23)
  and [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
  by @vezmenov for selection and clocks. The article is CC BY 4.0.
  A separate file license is unconfirmed. No original data included.

From the repository root, set `D` to the external directory holding
both files. Tested with Python 3.14.7, NumPy 2.5.5, pandas 3.1.2,
xarray 2026.12.0 and rdata 1.1.0.

```sh
python3 -I experiments/buzz-layer-depth/depth.py \
  "$D/Manuscript_mtab_etab.Rd" "$D/Supplementary_data.Rdata" --details
python3 -I experiments/buzz-layer-depth/check.py \
  "$D/Manuscript_mtab_etab.Rd" "$D/Supplementary_data.Rdata"
```

[Source](../../experiments/buzz-layer-depth/depth.py) prints case locators, experiment omissions,
shifts and controls. H, C and A denote history, time at depth and buzzes.
[Check](../../experiments/buzz-layer-depth/check.py) shares the source reader and uses separate
logic for dive selection and unrotated errors on all three samples.
