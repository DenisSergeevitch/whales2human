# T01 · Can a descent speed cutoff separate the local contrasts?

@ivan-magda with OpenAI Codex, 2026-12-28. Exploratory audit of known
outcomes. Closest is [#2786](../../theories/failed/within-tag-listener.md#could-both-dives-be-compared-inside-recording-labels)
on the same six Dominica dates including both sw061b crossings on March 2,
2015. A fast stay at least as fast in prior downward motion as a matched
slow departure would defeat every increasing speed cutoff for that pair,
even though both have the same binary motion flag. I expect at least one.
This checks a rival to interpreting zero fast departures as a tempo contrast.
[#4288](https://github.com/DenisSergeevitch/whales2human/pull/4288)
checks held-date calibration instead. See the [movement guide](../../theories/current/listener-summary.md).

Use only [#172's derived manifest](../t01-listener-events.csv) at caacb32b,
SHA256 95b89c5076d2f372b1fe1b3776d468ccae54cd2e18d51787ebeb9278c2dd78d6.
Read the parent results (0/58 fast vs 5/261 slow), schema, initial rows and
tag counts. No training or reserved observations. Group all simultaneous
views by date, including any reannotations. April 16 (106b) and 29 (119a/b)
2014, March 2 (061b), 19 (078a/c), 26 (085a), 31 (090a/b) 2015.
Use the entire table as published. Keep overlap=0 then cross_tag_dup=0
as in [#2786](../t01-local-support/plan.md). No rematching of echoes or tags.
[Updated duplicate map](../../tools/coda-pairs.md) cautions against assuming
all views distinct. Only the single-tag positive date enters comparisons.

Inherit [#172](../t01-listener.py) labels. At click five of a non-wearer
role's coda, wearer depth at most 10 m, span below 0.5 s predicts depth
above 30 m within 60 s. Compare reported speed (m/s positive down, five
seconds ending one second before click five, rounded to .001). This may
include early clicks. No new claim about arrival, attachment or identity.

For each slow departure row compare **all** fast stays on same date, tag,
REC, whale role and descending flag. Abstain if empty. Print IDs and speeds,
count rows and crossings (223 alone, 932/935/938/940 together) with any
fast speed >= slow speed. Zero among supported rows defeats the prediction,
no support is inconclusive. Also report inclusive containment in fast speed
range (interpolation), and require strictly greater speed by over .001
to challenge rounding ties. Drop only role as a sensitivity to sparse labels.
Check whether a single cutoff could separate all supported slow departures
from all their fast controls (minimum positive speed > maximum control),
then challenge it with all slow stays in those same cells. Report date
counts and remove each date. These are exact sample constraints, no
population inference or test of absence. No progress check possible.

Run python3 -I experiments/t01-speed-support/audit.py from root.
Verify extrema and row counts independently with SQL. If comparisons fail,
seek more crossings with both tempos at comparable prior movement on
synchronized tags. No new request to researchers.

## 2026-12-28 after scoring

Both reversals used fast row 923. As a post hoc leverage check repeat the
primary support and ordering counts deleting that one control, keeping
all other rules. This is selected on the answer.
