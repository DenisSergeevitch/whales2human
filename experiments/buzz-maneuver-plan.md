# Does the movement contrast after a repeat travel to other encounters?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory follow-up to
[T-515](../theories/failed/effort-shift.md) and [T-179](../theories/failed/repeated-buzz.md).

In all four 2019 pairs B more often made more strokes with less vertical
movement after a second minute with a buzz start on A. Yet adding or
subtracting five percentage points hurt on three pairs. Perhaps the
contrast travels but that adjustment was too large and ignored how
predictable a repeat was. If A's repeated rapid feeding clicks mark
local search, an unexpected repeat should raise the chance of that
combination on B. Shared dive phase, prey and B's existing trajectory
could explain the entire contrast.

## What is already known

Read the parent results (91/557 vs 30/269 in 2019), the #495
[stroke transfer](../theories/failed/stroke-transfer.md), methods,
source metadata, hashes and coverage. The older minutes were training
data for #179's reversals. I have not computed this joint endpoint on
them. No matching open T-515 transfer or personal draft found. All
dates have prior uses, including studies of the components. No fresh
reservation, independent confirmation or assumption of new individuals.

Use only the two version-checked minute tables below. The clock ranges
are first to last row starts, rounded down to minutes, in table time.
Keep all views, overnight continuations and annotations of each group
together, including the overlapping S101B and S299R records. No partial
dates. Read each suffix as swYY_ followed by the suffix.

| Role and group | Tag | Coverage |
| --- | --- | --- |
| Fit 2019-1 | 241a | Aug 29 08:33 – Aug 30 07:58 |
| Fit 2019-1 | 241b | Aug 29 09:43 – Aug 30 06:36 |
| Fit 2019-3 | 244a | Sep 1 19:20 – Sep 3 05:54 |
| Fit 2019-3 | 245a | Sep 2 19:23 – Sep 3 08:15 |
| Fit 2019-8 | 255b | Sep 12 07:11 – Sep 13 00:49 |
| Fit 2019-8 | 255c | Sep 12 08:04 – 16:15 |
| Fit 2019-9 | 259a | Sep 16 09:25 – 15:27 |
| Fit 2019-9 | 259b | Sep 16 10:28 – Sep 17 08:59 |
| Test 2005-199 | 199a | Jul 18 11:35 – Jul 19 13:13 |
| Test 2005-199 | 199b | Jul 18 13:13 – Jul 19 02:31 |
| Test 2005-199 | 199c | Jul 18 15:27 – Jul 19 04:18 |
| Test 2017-182 | 182a | Jul 1 17:36 – Jul 2 13:43 |
| Test 2017-182 | 182b | Jul 1 17:36 – Jul 2 05:58 |
| Test 2017-186 | 186a | Jul 5 19:00 – Jul 6 11:43 |
| Test 2017-186 | 186b | Jul 5 23:40 – Jul 6 13:29 |

* [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et al.,
  Supplementary_data.Rdata at 0a36e4c7cccc514bf19796b3ae5f087bda9d4904,
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Use fitBool_baseline, including possible post-exposure periods.
* [S148M](../SOURCES.md#s148m-norwegian-minute-records), Isojunno,
  Manuscript_mtab_etab.Rd, SHA-256
  `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  The common two-hour offset cancels in 2005. Stop through the last
  required boundary at 22:18 UTC Jul 1 or 04:12 Jul 6 in 2017.

Use #179's separate field assignments and wearer marks, based on
[S95T](../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../SOURCES.md#s101t-paired-tag-times) and
[S164F](../SOURCES.md#s164f-double-deployments). Exclude all other
devices, especially same-whale 248/250. [T-401](../theories/failed/norway-pair-separation.md)
found evidence of sustained proximity only on 241. Minute summaries
cannot verify attachment throughout, resolve competing clicks, echoes,
direct paths, sample or filter delays, clock drift, arrival or hearing.
These are forecasts across records of different animals. Abstain on
individual acoustic order and any claim about a heard signal.

## Frozen test

Use both directions and 199a→b→c→a, once per B minute. Rebuild
#515 eligibility and features from #179 at 46fb70d4b. At boundary t
B must be at least 100 m deep with last absolute depth change ≥10 m.
Take A's last boundary u at least 60 but under 120 s earlier. Require
five complete preceding minutes on each 60 s grid with finite stroke,
buzz and depth fields and covered depth at the boundary. Require a
start at A in [u−120,u−60). X is any start in [u−60,u), against
an explicit zero which permits ongoing clicks. No future marks at issue.
Abstain separately by X for missing B depth or period through t+120
or missing strokes in the two target minutes.

Compare B's next two minutes to its last two. Y=1 only for **more**
total strokes and **less** summed absolute minute depth change. Ties
fail. Use #515's 40 nearest neighbors in all 2019 cases, Euclidean
after training population standardization (constant divisor 1, stable
ties). H uses B's ten #179 features plus #515's two preceding totals
and prior occurrence. C uses all #515 features including A's movement,
earlier starts and relative depth. Estimate q, the repeat frequency,
from C's neighbors. Set w to the equal-pair mean of the four raw 2019
event rate differences (repeat minus zero). F = clip(C + w(X−q), 0, 1).
Also replay the original ±.05 update on C. No tuning.

Average Brier loss within each test group and then equally across the
three. Require ≥20 cases, both cues and at least one event per group
or call inconclusive. Retire F unless it saves ≥.001 over **both**
H and C and beats C on ≥2 groups. Report raw rates separately. A
candidate must also beat C after dropping each group, where the last
two minutes did not already show Y against the previous two, under
±20 s shifts of A relative to B and reversing the 199 cycle, and above
the 95th percentile of 1,999 circular rotations of X within ordered
direction (sorted keys, eligible order, identity allowed, NumPy seed
515, keep q fixed). Otherwise inconclusive. Report the central 95%
of all 27 group resampling means and changed decisions under shifts.

Check the same outcome over the four minutes ending at B's last boundary
at or before A's anchor minute began, where covered. A repeat advantage
already as large then blocks a response interpretation. Mask later
values and check issuance. To distinguish poor calibration from lack
of signal, bound the best possible Brier saving over C for **any**
w in [0,1] in hindsight, accounting for clipping. This cannot rescue
the primary rule. Recount rows and losses independently. Keep every
miss reproducible via
`python -I experiments/buzz_maneuver.py INPUT_DIR --cases`.
