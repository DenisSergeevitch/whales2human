# T-1273 · Replay the test after two minutes without a new buzz

[Report](../../theories/failed/buzz-after-gap.md) · [plan](plan.md)
· [decisions](decisions.md) · [PR #1273](https://github.com/DenisSergeevitch/whales2human/pull/1273).

## Reproduce

Run from the repository root in a POSIX shell. Use Python 3.12 (tested
with 3.12.14), pip and curl. Keep `D` outside the checkout. Three
original downloads, no supplied R code, saved models or manual alignment.
[score.py](score.py) and [check.py](check.py) check the SHA-256
digests before parsing. The latter lists the full expected digests,
including the CSV inside the ZIP.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
P="$D/env/bin/python"
E=experiments/buzz-after-gap
"$P" -m pip install --no-cache-dir numpy==1.26.4 pandas==2.2.3 scipy==1.16.2 rdata==1.0.0 xarray==2024.11.0
curl -fLsS --retry 2 'https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd' -o "$D/Manuscript_mtab_etab.Rd"
curl -fLsS --retry 2 'https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata' -o "$D/Supplementary_data.Rdata"
curl -fLsS --retry 2 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/S101B.zip"
"$P" -I "$E/test_synthetic.py"
"$P" -I "$E/score.py" "$D" --rows "$D/forecasts.csv"
"$P" -I "$E/challenge.py" "$D" "$D/forecasts.csv"
```

Expect three passing tests, `RETIRE`, 196/1,583, saving −.000220316
nats per minute, 1/3 groups ahead, and 0/81 reaching .001. The last
command also runs [the independent check](check.py). It joins forward
from A, fits by augmented least squares, enumerates all 120 orders
and reconstructs rotations. It verified 7,897 rows including alternative
clocks (absolute tolerance 1e−10, exact text and keys). A second
calculation checks reproducibility on the same encounters.

To inspect all losses and classification misses, use the same shell.
Each row identifies A's last source minute (`ar`), B's target (`br`),
the A minus B clock shift in seconds (`offset`), newest-first flags,
outcome `y` and all forecasts. Only the zero shift is primary.

```sh
"$P" -I - "$D" <<'PY'
import pandas as pd, sys
from pathlib import Path
folder = Path(sys.argv[1])
d = pd.read_csv(folder / "forecasts.csv", dtype={"flags": str})
d = d[d.offset == 0].copy()
d["miss_M"] = (d.m >= .5) != d.y
d["miss_R"] = (d.r >= .5) != d.y
print(len(d), (d.gain < 0).sum(), d.miss_M.sum(), d.miss_R.sum())
d[(d.gain < 0) | d.miss_R | d.miss_M].sort_values("gain").to_csv(
    folder / "misses.csv", index=False)
PY
```

Expect 2,373 directed rows. R improved 300, tied 1,780 and worsened
293. M and R each missed 270 at .5. This cut is descriptive only.
No row-level output belongs in Git. To reproduce the motivating
2019 subgroup separately, use the [parent code](../buzz-weights/score.py).

```sh
"$P" -I - "$D" <<'PY'
from pathlib import Path
import runpy, sys
d = runpy.run_path("experiments/buzz-weights/score.py")["decisions"](Path(sys.argv[1]))
s = d[(d["shift"] == 0) & (d.clear == 1)].groupby("group").gain
print(s.agg(["size", "mean"]), s.mean().mean())
PY
```

Expect 540, 285, 340 and 118 minutes, mean saving +.003606459.
Those 1,283 minutes are a subgroup of the 2,871 common targets
in [T-1226](../../theories/failed/buzz-weights.md). Here we refit
on all 2,874 eligible 2019 minutes at the reported clocks.

## Observations and overlap

- [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
  Saana Isojunno, St Andrews, 2020, CC BY 4.0. Credit the 2005 and
  3S teams and Isojunno et al. for the deployments, annotation and
  minute summaries. `Manuscript_mtab_etab.Rd` (966fe648…60bb).
  Use `mtab`, `Session == Baseline`, `Start_UTC`, `sfromtot`,
  `depth_first`, `fl_rate`, `nBUZZ` and `BUZZ_prop`.
- [S101B](../../SOURCES.md#s101b-buzz-tables), Isojunno &
  Miller, 2018. Credit Mark Johnson, Peter Madsen and the field crews
  for collection and access, the authors for the acoustic audits.
  Data Sheet 1 (2b11e1a8…7be5), `IsojunnoMiller_2018_btab.csv`
  (23bf8dd4…4c57), deployment and `sfromtot` only. Article CC BY.
- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
  Wensveen et al., 2025 and 3S-2019-OPS crews. `Supplementary_data.Rdata`
  (aba021b7…d7b8) from revision `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`.
  Use `mtab`, `fitBool_baseline`, `datetime`, `depth_first`,
  `fluken` and `BUZZ_pres`. Article CC BY 4.0. Separate redistribution
  rights unclear for S160W and S101B. Link to the originals and publish only
  methods, aggregate results and row locators.

Each row below is one tag. S160W fits the models. S148M evaluates
them. S101B reuses each S148M deployment for a timing check only. Dates are on
the tables' clocks, including both sides of midnight. Columns show
all recorded bins, bins in the study mask before further screening,
and S101B onsets in known S148M bins out of all S101B onsets. The scorer prints
the exact start and exclusive end of each minute table.

| Source | Deployment | Dates | Minutes | Mask | Matched to known bins / onsets |
| --- | --- | --- | ---: | ---: | ---: |
| S160W | sw19_241a | Aug 29–30 | 1406 | 1074 | |
| S160W | sw19_241b | Aug 29–30 | 1254 | 998 | |
| S160W | sw19_244a | Sep 1–3 | 2075 | 1749 | |
| S160W | sw19_245a | Sep 2–3 | 773 | 601 | |
| S160W | sw19_255b | Sep 12–13 | 1059 | 854 | |
| S160W | sw19_255c | Sep 12 | 492 | 473 | |
| S160W | sw19_259a | Sep 16 | 363 | 241 | |
| S160W | sw19_259b | Sep 16–17 | 1352 | 1115 | |
| S148M + S101B | sw05_199a | Jul 18–19 | 1539 | 1539 | 126/143 |
| S148M + S101B | sw05_199b | Jul 18–19 | 799 | 799 | 191/201 |
| S148M + S101B | sw05_199c | Jul 18–19 | 772 | 772 | 215/242 |
| S148M + S101B | sw17_182a | Jul 1–2 | 1208 | 437 | 141/142 |
| S148M + S101B | sw17_182b | Jul 1–2 | 743 | 281 | 87/88 |
| S148M + S101B | sw17_186a | Jul 5–6 | 1004 | 811 | 182/188 |
| S148M + S101B | sw17_186b | Jul 5–6 | 830 | 271 | 278/278 |

All seven groups had been studied, including in [T-547](../buzz-within/),
[T-1180](../buzz-order/) and T-1226. Join both directions, nights,
other sensors and overlapping annotations on the same side of the
[split](plan.md#swap-the-archives). No use of S299R or S429C as
additional observations. Exclude all unlisted tags, including short
or cross-experiment overlaps 254a and 255d and [same-whale
copies](../../theories/failed/two-tags.md) 248a/b and 250a/b. No
guarantee of different individuals across groups. No reserved dates.

### What the timing can establish

Use the field teams' deployments, tag records and original wearer
assignments independently of the tested timing. See the
[2005](../../SOURCES.md#s95t-norway-deployment-clocks),
[2017](../../SOURCES.md#s101t-paired-tag-times) and
[2019](../../SOURCES.md#s164f-double-deployments) records and
[T-401](../../theories/failed/norway-pair-separation.md).
The only pair with evidence of sustained proximity, 241, is in training.
Attachment throughout each scored interval is assumed from the study
records, masks and depth. We cannot check every minute of contact.

[Isojunno & Miller](https://www.frontiersin.org/journals/ecology-and-evolution/articles/10.3389/fevo.2018.00200/full)
used listening and spectrograms to mark a change in level or spectrum
leading into rapid clicks (>5 Hz). [Wensveen et al.](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/31812/Wensveen_2025_MPB_Distance-matters-to-sperm-whales_CC.pdf?sequence=1#page=3)
describe 120 kHz acquisition and 96 kHz inspection for 2019.
Our unit is a 60 s annotation bin. We do not infer a common audio
rate, a direct peak at B, propagation time, audibility, filter delay
or a bound on clock drift. The 30 s guard separates annotations.
Echoes, competing sources, masking, clipping, missed starts and
pursuits underway remain possible. No arrival order assigned.

Use integer tenths of seconds for the minute grids. The shared 2005
two-hour offset cancels within group. Put S101B onsets on the
[recording clock](../../theories/failed/buzz-strokes.md#why-the-clock-matters)
using `Start_UTC − sfromtot`, then bin by elapsed milliseconds.
Of 1,282 starts, 1,220 fall in known S148M bins. Counts differ in 13 of
6,409 known bins. Another 486 bins have unknown counts. Keep all
original S148M marks for the primary test. For the fine timing comparison,
require all five A counts to agree. In each occupied bin add the mean
fractional start position minus .5 to its timing weight before scaling.

## Selection and forecasts

Screen directed opportunities in the order shown. Require five
complete baseline bins of depths, strokes and binary starts on each
tag. Use first depth at B's forecast boundary t, assumed immediately
available. A's latest bin must end in (t−90 s, t−30 s]. Keep B at
depth ≥20 m with two explicit zeros before t and predict at least
one marked start in [t, t+60 s). A zero permits ongoing clicks.

| Group | B boundaries × available partners before screening | B history or depth missing or outside mask | Shallow | Recent B start | A history excluded | Target outside mask | Scored | In all clock settings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 | 1951 | 1241 | 300 | 134 | 1 | 0 | 275 | 275 |
| 186 | 1834 | 762 | 203 | 272 | 333 | 1 | 263 | 263 |
| 199 | 6220 | 996 | 1756 | 1210 | 422 | 0 | 1836 | 1835 |

Of those eligible before checking the target, 1/1,950 with latest
A flag zero and 0/425 with one fell outside the B target mask. No
other missing outcome. Require the same B tag, B row and A tag
under every clock shift. This removes one nominal 199 row with a
latest A start. Masks and common support are retrospective selection,
never predictors. The scorer flips every observed later mark including
B's outcome in a central example for each of ten directions. All inputs
remain unchanged. See [tests](test_synthetic.py) for exact boundaries,
missing marks, triplet weighting and the clock tie.

Fit all 2019 histories before the two-zero restriction. Of 8,774
boundaries, exclude 1,773 for B history or depth, 2,037 shallow,
2,077 for A history and 13 outside the target mask. Use 1,291,
471, 727 and 385 in chronological group order.

Use [T-1180](../buzz-order/README.md#calculation) with training-only
scaling, ridge penalty 10 on slopes and the [T-547](../buzz-within/score.py)
features. H uses B's first depth, changes over one and five minutes,
latest and mean strokes, two latest flags and five-minute total.
C adds A's first depth, changes, strokes, earlier four-flag total,
penultimate flag, depth difference and lag. Fit q for A's latest flag
X on the same features as C. M averages
`logistic(logit(H) + log(1.5) × (X − q))` over the 120 orders of A's
five binary flags. Recompute q for each order, fixing movements.
Uniform reordering is a comparison rule. It need not model how
likely different orders are at that depth.

Let d be log(1.5) times the dot product of A's newest-first flags
with (2, 1, 0, −1, −2), divided by 4. R adds d to logit(M), the
mirror subtracts d. Score −log(probability of observed outcome).
Average **losses** over A for each B minute, then over minutes in a
group, then over groups. Of 1,583 B minutes, 790 have two eligible
partners. 691 have at least one mixed A history (1–4 marked minutes)
and 551 have a nonzero timing change from at least one A.

| Group | Starts / mixed minutes | C loss | Mirror loss | Movable minutes | Rotation loss minus R | M minus R with zero prior buzz time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 | 26/119 | .477368 | .477649 | 108 | −.000002 | −.000489 |
| 186 | 10/96 | .305581 | .320482 | 88 | +.000662 | +.000897 |
| 199 | 48/476 | .324232 | .320878 | 449 | −.000483 | −.000289 |

Rotate d through every circular shift (including zero) within
directed pair, uninterrupted B baseline stretch ≥20 m and fixed A
count. Keep M fixed. Only cells with distinct d values can change.
This preserves local opportunities, though the association with
movement may change. A deep stretch is a proxy for a dive.

Before A's latest bin, B started in 27/289 raised, 37/304 lowered
and 182/1,780 unchanged rows. At target the counts were 32, 36 and
210. Mean B depth change in the last complete minute before that A
bin was −10.90, −6.66 and −.56 m respectively (positive down).
In the minute ending at t it was −7.97, −4.01 and +1.53 m. Earlier
movement could reflect dive phase. These directed summaries can
include the same B twice.

Requiring zero `BUZZ_prop` in both prior B minutes retains 1,531
minutes. Checking the five A counts against S101B retains 2,352
directions on 1,579 minutes. The savings on that matched subset,
before and after using within-minute starts, were −.001025 to
−.001581 (182), +.001310 to +.000869 (186) and −.000260 to
−.000253 (199).

## How much could retuning buy?

For the planned clock check hold tag a fixed in each group. Move
182b, 186b, 199b and 199c independently by −15, 0 or +15 s. The
relative offset can reach 30 s between 199b and 199c. Across the
81 settings, saving runs from −.000253321 to +.000556188.
Moving 182b 15 s earlier changes 135 five-flag histories and
reverses 13 timing updates. For 182b row 21788, 182a row 20558
(`10010`) becomes 20557 (`00101`). The prediction now falls and B
has no start. On 186 the selected bins never change. On 199 up
to 406 histories change and up to 35 updates reverse.

For a common nonnegative multiplier w on d and a fixed M, the
saving per outcome y is

```text
S(w)  = y w d − log(1 + M (exp(w d) − 1))
S′(w) = d (y − p)     with p = logistic(logit(M) + w d)
S″(w) = −d² p (1 − p) ≤ 0
```

These slopes add with the same positive weights as the score.
A nonpositive initial slope rules out any gain (182 and 199).
Otherwise bracket the zero of the slope by bisection. At a point
u with nonpositive slope the tangent bounds every w ≥ 0 above
by `S(u) − u S′(u)`, now using the weighted sum. On the recorded
clocks a common multiplier near .268149 gives an upper bound of
.000034264 nats.

### Post hoc joint check

[challenge.py](challenge.py) also allows **continuous** offsets in
the same ranges and different strengths by pair. This makes success
easier. Adapt the discontinuity check in [T-1230](../../theories/current/buzz-history.md#a-tenth-of-a-second-can-change-which-minute-counts).

1. An A history qualifies for 30 ≤ lag < 90 s. The minute grids
   have no skipped timestamps. The displacement span is at most
   60 s, so the grid extremes cover every possible bin on the
   common rows. Split at the exact changes, test ties separately and
   take one-sided limits with the interior bin. For the later letter
   relative to the earlier, the switches are −11.2 s (182), +2 s,
   +5 s and −27 s (199ab, ac, bc). At a tie both directions can take
   the newer bin.
2. With bins fixed, all q logits have the same lag coefficient.
   Each term in M is monotone in the same direction. For every
   w ≥ 0, smaller M favors a positive d and larger M favors a
   negative d. Give each row its preferred endpoint M, even when
   those choices conflict.
3. Use the tangent bound for each pair and interval, keeping the
   original B-minute weights. Take each pair's largest bound even
   if the three offsets in 199 cannot agree. Sum within group and
   average the three groups. The ceiling is .000685656 at w = 1
   and .000735322 with free nonnegative strengths (rounded up).
   These are bounds, not achieved forecasts. They cover fixed
   displacements and fixed fits, excluding drift, changes to the
   target set and different timing shapes.

As further stress tests, drop one B minute or one deep stretch,
drop each training pair and refit, and apply the
[T-878](../../theories/failed/buzz-second.md) 2017 pre-exposure
windows to both histories and the entire target. The last check
removes two 186 targets, giving −.000218359 with 2005 retained.
See the [decision record](decisions.md) for the order of the tests.
