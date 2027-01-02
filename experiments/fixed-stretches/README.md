# A late excess changes when comparison marks must keep the same stretch

T-4443 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**The planned prediction failed.** The ten-second contrast fell
from +0.1734 to +0.0389 marked starts per cue. The quick four-second
contrast changed from −0.0229 to +0.0289. Both use the same cues
and timing. A new [endpoint check](padding-plan.md) shows that the
amount of change depends strongly on how precisely the comparison
is required to match the first and last marks.

[Original plan](plan.md) · [Schema decision before scoring](schema.md)
· [All aggregates](results.txt) · [Failed prediction](../../theories/failed/fixed-stretches.md)

## What is being compared?

[@crimeacs's T-4416](https://github.com/DenisSergeevitch/whales2human/pull/4416)
compares starts marked as somebody else after a proposed wearer
call during sinking with those after the same wearer's other calls.
The pressure contrast uses samples before the start.
Its two gates required a quick increase **and** a ten-second
asymmetry. The first did not pass. We preserve that decision.

We independently reconstructed the two mean contrasts using the
same annotations and the published rotation rule. The comparison
takes a stretch from the first to the last marked start, splitting
at gaps over 60 seconds. Keep wearer marks fixed and translate the
other starts together, wrapping on a circle four seconds longer
than that stretch. Subtract the average translated count from the
actual count in each time bin. Compare these residuals between
sinking and other cues within each eligible wearer group, weighting
by $\sqrt{uv/(u+v)}$ for u sinking and v other eligible cues.

The first or last mark may itself belong to the translated series.
A free shift can remove that endpoint, insert a later one or create
a new break. We therefore also average over only the shifts that
would give the same first and last marks, no extra break and the
same number of distinct times. We keep the original classification
and detection decisions fixed. This is a sensitivity analysis.
Requiring the endpoints can also hold fixed part of a genuine
response. Neither comparison is known to generate a valid
behavioral null distribution.

## What moved?

Every interval excludes its left endpoint and includes its right.
The last column adds the first two and subtracts the next two.

| Comparison | 0 to 4 s | 4 to 10 s | −4 to 0 s | −10 to −4 s | Asymmetry |
|---|---:|---:|---:|---:|---:|
| Original continuous shifts | −0.022925 | +0.184924 | −0.065090 | +0.053690 | +0.173399 |
| All microsecond shifts | −0.022925 | +0.184924 | −0.065090 | +0.053690 | +0.173399 |
| Keep the same stretch | +0.028933 | +0.106280 | −0.015400 | +0.111703 | +0.038910 |

The later forward residual is positive and exceeds half of the new
contrast. But the corresponding earlier residual is even larger.
Together the two late bins contribute **−0.005423**, down from
+0.131234. Only about 22% of the original ten-second contrast
remains, below the required half. These are counts of annotated
starts. No conditional test of significance or new gate pass is
inferred from a change of sign.

The [original transcript](https://github.com/crimeacs/whales2human/blob/9afbf1d14cd0ce0db0a5af692b5230aea2fc86b8/experiments/diving-answer/answer.txt)
reports −0.023 and +0.173. The plan's 25 excluded zero marks
resolve into **23** matches to a wearer mark as in that transcript,
plus two collapsed coincident zero starts. We recover 2,328
distinct zero times and 1,288 eligible cues, 506 sinking.
The group screen retains 1,247 cues including 475 sinking in
12 groups. This checks means, not the original simulation draws.

Of 140 stretches, 96 have an eligible cue and 78 have both an
eligible cue and another retained start. Only phase zero remains
in **24 of those 78**, with 296 eligible cues before the group
screen. The median admissible fraction over 78 is
$9.24\times10^{-8}$, while the mean is 0.145. Every stretch
with just one allowed phase has zero residual. The exact endpoint
rule can be almost uninformative.

## Dependence and screening

All 14 deployment dates are reused. The panel with eligible cues
covers 22 tags. No new animal, population or independent recording
is established by this recount.

* Omitting each date and refitting group eligibility gave a range
  +0.00605 to +0.07498 for the restricted asymmetry. None retained
  half the corresponding unrestricted score. The restricted quick
  residual ranged from +0.01943 to +0.04208.
* With one tag per day, 10 groups remained. The asymmetry fell
  from +0.200806 to +0.092875. With all views and equal group
  weights it fell from +0.229116 to +0.057939.
* The [stricter panel](plan.md#dependence-and-recording-checks)
  removed 177 rows on clock-flagged deployments and 65 beyond
  the wear limits in the remaining deployments. Sixteen stretches
  with incomplete click sequences accounted for 974 more rows.
  The extra overlap check removed 99 possible other marks. Two
  cues failed the pressure check. The nine remaining eligible
  groups contributed 842 cues, 338 sinking. The ten-second score
  went from +0.129324 to +0.040346, and the quick score from
  −0.018968 to +0.023875. This panel changes both coverage and
  classification opportunity.

## How precisely must we hold the endpoints?

The [post hoc grid](padding-plan.md) relaxes both endpoints by
the amount shown, keeping the count of distinct times and the
60-second rule. Compare all four seconds of padding after the
stretch with two at each end. The entries are ten-second contrasts.

| Endpoint tolerance | Padding after | Equal padding |
|---|---:|---:|
| Exact | +0.038910 | +0.038910 |
| 1 ms | +0.041798 | +0.042516 |
| 10 ms | +0.062917 | +0.064481 |
| 100 ms | +0.094270 | +0.103507 |
| 1 s | +0.184753 | +0.166929 |
| 2 s | +0.181192 | +0.166751 |
| No endpoint condition | +0.174394 | +0.159615 |

At 100 ms the half threshold is already met on both grids.
The effect of removing the endpoint restriction greatly exceeds
the difference between a continuous and a microsecond shift.
Keeping only the gaps and distinct count changes little. These
are choices of control, not estimates of clock accuracy.

## Why the counting works

On the microsecond circle, the order or admissibility of a shift can
change only when a moving mark wraps, meets a fixed time or endpoint,
or is exactly 60 seconds from a fixed time. Between such boundaries
the gaps of successive moving marks are fixed. [phase.py](phase.py)
isolates the boundary ticks and counts allowed shifts by integer
interval lengths. If an endpoint must be occupied by a moving mark,
only the shifts landing one there need consideration. For each bin
and other mark, count allowed shifts landing in the bin using prefix
sums of those lengths.

[check.py](check.py) instead forces every nonfinal time to have a
successor within 60 seconds and intersects the resulting sets of
allowed shifts. It also recomputes bin totals by interval overlap
and applies signed weights per cue. All intervals and totals agree
on both panels. Direct enumeration checks 23,136 small artificial
circles. The independent computation concerns the phase geometry
and aggregation. It shares the input screening.

## Data and reproduction

Use the [S19A retagging](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
of the Dominica Sperm Whale Project via Maor Assayag, Shane Gero,
Orr Paradise and Roee Diamant. Supply this table as S19A.csv.
PROJECT is a [checkout of the source project](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce)
with the [pressure context](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce/experiments/galapagos-ocean/extensions/dominica)
from [Jacobs et al., S06](https://doi.org/10.17632/msvscjgtfp.2),
plus its tools directory. [inputs.py](inputs.py) checks file
digests, accepting CRLF for project files. Use the original retagged
file bytes. Run in this experiment directory with Python 3.12.

```sh
python3 -IB gates.py S19A.csv PROJECT
python3 -IB check.py S19A.csv PROJECT
python3 -IB padding.py S19A.csv PROJECT
```

Compare [results.txt](results.txt). No raw records or tag-specific
summaries are included. The [screen](inputs.py), [contrast](gates.py)
and [padding test](padding.py) run without network access or packages.

The [listener guide](../../theories/current/listener-summary.md)
requires information these marks lack. Local timing does not establish
distinct sources, direct paths, cue arrival at another whale, or
continuous coverage. An absent mark is not silence. A new test would
fix coverage independently of subsequent calls, validate source
assignment and use the listener's prior movement and pace.
