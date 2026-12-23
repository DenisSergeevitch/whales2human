# T-480 replay

[Result](../../theories/failed/search-heading.md) · [Plan and decisions](plan.md)
· [Click table and clock credits](../../SOURCES.md#s480c-dominica-search-clicks)
· [Motion files](../../SOURCES.md#s06-depth-and-posture) · [SHA-256](files.sha256)

From the project root, with curl and Python 3.12 (tested on 3.12.16),
use an external folder for roughly 905 MB of inputs and all row outputs.
The download helper reads the link from Marques's pinned supplement as
text. It never runs R. Alternatively put the author's `clall.txt` at the
top of D and the ten listed Mendeley v2 files under `D/S06/`.
The helper uses the [Elsevier v2 catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2)
from [#1515](https://github.com/DenisSergeevitch/whales2human/pull/1515).
For the missing half of March 2 an [original download of sw15_061cprh10.mat](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/3c1456de-323f-4367-a277-e6e1c3156c4d/file_downloaded)
on 23 December 2026 gave 31,003,776 bytes, SHA-256
`be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2`.
This matches the [original pin](files.sha256). Place it under `D/S06/`
if you have the other files. No manual labelling or selection.

```sh
D=../heading-data
E=experiments/search-heading
python3.12 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.3.5 scipy==1.16.3
"$P" -I "$E/fetch.py" "$D"
"$P" -I "$E/test_score.py"
"$P" -I "$E/score.py" "$D" --rows "$D/dev.csv"
"$P" -I "$E/score.py" "$D" --later --rows "$D/april.csv"
"$P" -I "$E/check.py" "$D" "$D/dev.csv" "$D/april.csv"
"$P" -I "$E/challenge.py" "$D"
```

Expect five synthetic tests, 2,425 development forecasts (.250948425
to .252443005), 506 separate forecasts (.246253841 to .249062754)
and 2,931 rows confirmed. `check.py` reopens the inputs, uses decimal
timestamps, direct gap windows, lag differences, trigonometric sums
and a separate equation solver. It compares all forecast keys, both
flags, changes in angle, probabilities and losses within 1e−8. It
checks the primary calculation on the same observations. The final
command runs only post hoc development diagnostics.

In the local CSVs, `t` counts seconds on the first tag, even when the
second is A. The two line numbers identify the ends of the most recent
qualifying gaps in `clall.txt` (header 1). Medians are in seconds and
angles in degrees. Positive `prior` means closing over the preceding
5 s. Positive `change` means closing over the next 10 s. Filter
`cue_loss > base_loss` for all 1,250 and 245 worse forecasts.

## Retest with the compass correction

Run `"$P" -I "$E/compass.py" "$D"` in the same shell.
[This check](compass.py) reuses [@abarsegov’s repair](../compass-repair/repair.py)
on a fresh copy of the verified April 29 tag in memory for each sign
choice. It leaves the source files and the original scorer untouched.
Only 119b of the ten tags here is flagged. Rebuild membership, history,
outcomes and both logistic fits each time. The last run drops April 29
from training and evaluation. Compare the counts and scores with the
[retest table](../../theories/failed/search-heading.md#does-the-compass-error-explain-the-loss).
The four rows give 440, 491, 443 and zero April 29 decisions.

## Coverage and source checks

One pair per date. Read 221,688 click marks on the first eight tags,
50,241 on the last two. No repeated times within tag. The first four
dates supply 219,428 gaps in the stated duration band and April 1
supplies 49,655. These are counts before the forecast screens. The
ten median absolute differences between depth at a click and the
sensor at or just before it were 0.04–0.82 m. This checks file
alignment within tags. It cannot establish the offset between tags.

| Date and tags | Both directions at grid | Shared risk | Too few recent gaps | Pitch | Angle | Scored | Different grid times |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 119ab | 6312 | 278 | 5116 | 265 | 213 | 440 | 259 |
| 2015-03-02 061bc | 4592 | 190 | 3340 | 273 | 187 | 602 | 339 |
| 2015-03-19 078ac | 6620 | 256 | 5100 | 257 | 253 | 754 | 432 |
| 2015-03-31 090ab | 6492 | 176 | 5016 | 369 | 302 | 629 | 372 |
| **Development** | **24016** | **900** | **18572** | **1164** | **955** | **2425** | **1402** |
| 2015-04-01 091ab | 7130 | 184 | 5934 | 352 | 154 | 506 | 293 |

Exclusions are sequential. A missing or stale gap is an abstention.
No further exclusions for depth, sensor history or missing endpoints.
We retained 127 and 27 endpoints with absolute pitch over 45°. Dropping
those in development still raised error 0.64%. After the shared-run
veto the two series may still contain the same clicks. Conversely,
similar genuine rhythms can trigger the veto. With the wider filter
(uses future data) error rose 0.56% on 1,281 and 0.64% on 297. With
a 10 s allowance it rose 0.45% on 2,458 and 0.80% on 535.

A separate pressure check every 10 s starting one second after the
second clock's origin rounded up found depths differing by more than
100 m at 1821/3157, 1107/2297, 1398/3311, 1011/3246 and 1538/3566 ticks,
in table order. These are simultaneous sensor samples throughout the
overlap, independent of the click screen. They argue against one
animal carrying both devices. Horizontal separation is unknown.

## How much could rescaling save?

For history probability p, predicted match probability q, actual
match M and outcome y, let r = p(1−p)(M−q). The frozen update adds
0.4r. Any strength k saves exactly

```text
mean[(y−p)² − (y−p−kr)²] = 2k mean[r(y−p)] − k² mean[r²].
```

Use equal-date means. In development the two means on the right are
.0007281783 and .0129820160. Their ratio, .056091, maximizes the
saving at .0163% of the original loss. On April 1 the first mean is
negative, so any positive strength loses. This applies only to the
specified correction with p and q fixed.

With **all answers visible** we also optimized nonnegative strengths
separately by date (.0740% saved), by match status (.0470%), by date
and match status (1.0766%), and by recipient tag and match status
(1.3255%). These are unconstrained quadratic optima apart from the sign.
The eight date-by-match weights go one way on April 29 (lower estimates
after mismatches only) and the other on all three March dates (raise
estimates after matches only). Simply adding each day's mean residual
to every prediction for that date saves **3.1062%** without using A's
new clicks. This is a check on calendar differences in calibration.
None of these fits to the answers is a forecast.
