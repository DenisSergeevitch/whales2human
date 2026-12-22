# A drop in regular clicking worsened forecasts of sustained ascent

On two Norwegian tag pairs, increasing the predicted chance of ascent
after the other whale's regular clicking declined raised error in all
four directions. Retire this specific rule. The data cannot establish
whether either whale heard the other.

@Oyshoboy · [T01](../current/dive-intention.md) · search 8 of 10 ·
[locked plan](../../experiments/ascent-start/plan.md) at a3aca0bb.
Codex chose and ran one exploratory test. No changed rules or alternative
fits after scoring. [T-216](regular-time.md) forecast clicking itself.
[T-174](gulf-ascent.md) tested feeding marks and a four-minute net rise.

## When the forecast was made

At B's minute boundary, B had risen at most 10 m in one minute
and 20 m in two. Both whales were at least 100 m deep at their anchors.
Predict two successive depth decreases of at least 20 m each.
Minute samples cannot rule out turns between readings or an ascent
already starting slowly. A's last completed minute ended 41.2 to
78.8 seconds before the decision on the test pairs. Compare regular
click activity in that minute to its preceding four-minute mean.
A full 60-unit decline adds 0.5 to log odds, a rise subtracts.
This is annotated duration, with no inference of silence from gaps.

Use [Isojunno 2020, S148M](../../SOURCES.md#s148m-norwegian-minute-records),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credit the
2005 and 3S crews and Isojunno et al. for collection, annotation and
processing. Reuse @vezmenov's T-216 reader and UTC alignment with
@Waland2's #148 clock work. Separate animals follow deployment records
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks) and
[S101T](../../SOURCES.md#s101t-paired-tag-times). Accept wearer labels
as supplied. Summary bins lack waveforms for rechecking competing
sources, echoes or direct paths. Millisecond clock joins and a 30 s
buffer cannot guarantee synchronization or allow a travel time check
without range. No alignment by observed behavior.

Fit on 18 July 2005 (199), hold out 1 and 5 July 2017 (182 and
186) with overnight records intact. Use baseline periods only.
B-only includes recent motion, pitch, fluking, clicking, feeding,
UTC phase and time deep. Context adds A's corresponding history
except latest regular activity, lag and relative depth. Time deep
counts preceding complete deep minutes up to 30, truncated at
coverage gaps. Unmeasured prey and dive stage could still explain
joint changes. Only training rows set scaling and ridge coefficients.

## Results

Sequential losses per ordered tag pair, pooled by deployment.
History includes session and coverage failures. Follow-up checks
require two further baseline depth samples. All retained rows scored.

| Group | Start | B history | B shallow | Rising | A history | A shallow | Follow-up lost | Kept | Positive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|199|6220|996|2714|1034|274|670|4|528|30|
|182|1951|1243|426|108|1|88|0|85|13|
|186|1834|764|256|270|297|63|1|183|7|

199 has 440 distinct B minutes including 26 positives because two
donors can qualify. Test minutes are unique per recipient. These
are overlapping opportunities clustered within dives.

Brier error, lower is better. Weight directions equally within each
deployment, then deployments equally. Rotation averages all nonzero
circular shifts of the update within direction. This preserves order
among eligible rows but breaks alignment with dive phase across gaps.

| Group | B only | Context | With drop | Reverse | Rotation |
|---|---:|---:|---:|---:|---:|
|182|.139827|.142686|.143823|.141463|.142775|
|186|.039906|.042173|.043248|.041472|.042681|
|Mean|.089867|.092429|.093535|.091468|.092728|

| A → B | Positives / minutes | Drops | Better / tied / worse vs context | Saving |
|---|---:|---:|---:|---:|
|182a → b|5/51|19|27/0/24|−.001030|
|182b → a|8/34|14|16/0/18|−.001244|
|186a → b|5/69|31|25/10/34|−.001742|
|186b → a|2/114|54|41/19/54|−.000409|

Both groups passed the 40-minute and five-positive minimum. Neither
met the 1% improvement requirement or beat either control. Leave one
deployment out and saving ranges from −.001137 to −.001076. Two
previously studied test encounters support no useful population
interval or valid significance test here. No p-value or claim at
the .005 family cutoff. The reverse control is no independent finding.

In 186, rows 24713 → 23958, a decline raised the forecast from .239
to .297 without sustained ascent. Rows 24785 → 24030 show the same
direction helping, .151 to .188 before ascent. No untouched group
remains in this sample. The next test needs new simultaneous tags
with measured arrivals and finer motion before the forecast.

## Replay

From the repository root with Python 3.12.8, no manual labels.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install rdata==1.1.0 numpy==2.5.5 pandas==3.1.2 xarray==2026.12.0
curl -fsSL https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/source"
"$P" -IB experiments/ascent-start/score.py "$D/source" --details
```

[Scorer](../../experiments/ascent-start/score.py) checks the S148M
SHA-256 via regular_time.SHA. POSIX class warnings are expected,
with numeric UTC seconds retained. A second implementation using UTC
dictionary lookups matched every B row and outcome. Fresh download
reproduced the mean vector above. Each case prints direction, A and B
row names, outcome, log odds adjustment, B-only, context and updated
probabilities, then context loss minus updated loss.
