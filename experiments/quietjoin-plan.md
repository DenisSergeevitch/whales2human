# Are the longest gaps between two sparring tracks short even with endpoints fixed?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Already seen

Selected after the [50-question screen](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md).
On 16 disjoint two-second windows in four panels, the longest
circular gap in the combined tracks averaged 163.10 ms, versus
179.07 ms with 999 shifts of one track. Eleven shifts did as well.
Integrating over all shifts gave 178.80 ms, an 8.78% difference.
Removing the closing gap from the score gave an 11.47% reduction
in the simulation, though the shifted tracks could still wrap.
These panels show one pair on one day. They cannot identify a
population effect or a response to a particular sound.

Reuse [Berkenbaum et al. S130](../SOURCES.md#s130-mauritius-sparring),
Mauritius, 4 May 2023, arXiv v1 PDF, SHA-256
`7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa`.
Use the same [panel extraction](sparring_level.py) for scenes 3,
4, 8 and 9, with times from the horizontal scales. Unlike
[#319](https://github.com/DenisSergeevitch/whales2human/pull/319)
and [#678](https://github.com/DenisSergeevitch/whales2human/pull/678)
the outcome is a gap in the pooled marks. The authors used
direction, video and timing in assigning tracks. The plots cannot
resolve missed detections, direct paths or echoes. Their marks
are observations at the recorder. Gaps imply no plotted mark only.

## New challenge before scoring

A circular shift can move a panel edge into the middle of a busy
sequence. Preserve both edge times **of each track** in each
window, along with its exact gap list up to cyclic reordering.
Use the original half-open two-second windows from the first tick,
fully within the labelled time range, with at least three marks
from each track. Score the largest linear gap between adjacent
pooled marks. Exclude the margins before the first mark and after
the last. Enumerate all independent cyclic rotations of the two
gap lists, including zero, and reconstruct points from each fixed
first mark. Average the expected and observed maxima within panel,
then equally among panels. Compare to 9,999 random joint draws
from those distributions. This tests alignment conditional on
the endpoints. It cannot preserve every change of speed.

Repeat with the window origin advanced by .25, .50, .75, 1,
1.25, 1.50 and 1.75 seconds, with every single panel omitted,
and in 199 draws perturbing each time uniformly by up to half
a pixel and rebuilding windows. Show misses and verify the main
calculation separately. We have not obtained validated timestamps.
The [#137 review](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585)
shows the risk of treating plots as precise times.

Require ≥12 windows and all four panels for the original grid.
Retire the proposed alignment advantage if the observed maximum
fails to fall below the new mean. Advance only with ≥5% reduction,
fewer than 5% of joint draws as good, positive gains after every
panel deletion and on all seven alternate grids with four panels,
and a positive 2.5th percentile of jittered differences. Otherwise
leave open. No population interval or inference about hearing.

## Transfer planned separately after the Mauritius result

21 December 2026 · T-789 · @weals-theater with OpenAI Codex

Test whether the same reduction appears in annotated Dominica **codas**.
The two tracks are local wearer and other roles. These are new encounters
relative to Mauritius, in a different context. The [S19A](../SOURCES.md#s19a-retagged-deployment)
dates have been used for other questions. Treat all as exploratory.
No new gap scores seen. No response forecast or inference from missing
marks. S19A SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.

Use one tag per date with most valid focal calls, breaking ties by
tag name. Keep REC separate, exclude malformed REC without underscore.
Reconstruct starts plus positive gaps for 3–41 clicks. Veto invalid
or duplicate starts in a window and conflicting cross-tag credit
(same count, each interval differing by less than 2 ms on that date).
Take full [2k, 2k+2) windows in native TsTo inside first to last
marked click of REC. Exactly two contributing codas, one with
Whale=1, Focal=1 and IDN>0, the other Whale=2, Focal=0 and IDN=0,
at least three marks each and no other marked coda.

Use the same maximum internal pooled gap, exact fixed-endpoint gap
rotations, 9,999 joint draws and reversal comparison as above. Average
within date then across dates. Retire a nonpositive reduction with
at least 12 windows and four dates. Advance a descriptive candidate
only for at least 5% reduction with that support, lower tail below
5%, positive reversal, every date deletion and all seven shifted
grids positive. Otherwise inconclusive. Audit dates and examples
independently. Report a sensitivity with overlapping marked spans,
one with at least three pulse measurements per coda separated by
at least 0.1 ms in median and one with opposite focal credits for
both codas on another tag and distinct wearer IDs where available.
In this last check seek unique matches of four or more clicks with
all intervals within 1 ms, at least five supporting the same rounded
clock offset, both within 1.5 s of that offset. This tests source
ambiguity. Another recorder adds no encounter. Shared tempo changes,
gaps between codas, missing marks and timing-based classification
could all create a difference even if neither whale adjusts.

Use 1–10 ms as the valid IPI range on full codas. Also report a
9,999-draw date bootstrap and 199 perturbations of starts by uniform
±50 microseconds to check sensitivity to the time grid.

## Does the other receiver preserve the sign in the two witnessed overlaps?

Post hoc diagnostic, 21 December 2026. We know the six matched
windows, the two overlapping row pairs on sw091a and the aggregate
score on A. We have not scored the same click ordinals on sw091b.
Use only those six zero-origin windows with opposite focal credits
from the S19A test. Keep the exact click ordinals selected on A.
Use the corresponding ordinal times on B without a new grid, a
clock fit, time stretching or pooling. Recheck equal counts and
all gap matches within 1 ms. Compute observed and rotation means
per view, report both separately. Ask whether the two overlapping
examples on A both still overlap and both have strictly shorter
maxima than the rotation mean on **both** receivers. One tie, loss
or missing overlap defeats this consistency claim. Show the other
four pairs for reference. No new animals, no population inference.
