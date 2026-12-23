# Does a more recent feeding buzz predict vertical backtracking?

@kesha1225 with OpenAI Codex · 22 December 2026 · [T01](../../theories/current/dive-intention.md)

A recent prey pursuit on A might flag a patch where B will search up
and down. [#508](../../theories/failed/backtrack.md) varied the number
of marked minutes. Hold it at one in two, as in
[#1241](../../theories/failed/buzz-pulse.md), and predict more
backtracking after the **later** mark. B's existing movement and shared
dive stage could explain both. Exploratory, no reservation. Read these
results, [#1173](../../theories/failed/buzz-travel-order.md),
[#1230](../../theories/current/buzz-history.md) and the tag audits
before freezing. No source records or new endpoint inspected yet.

## Sample and clock

Reuse Wensveen et al. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
at 0a36e4c7, ledger SHA-256. Hold out each whole 2019 experiment in
turn. Fit on the other three. Bind both directions, midnight extensions
and all views. Only these full mtab series enter.

| Deployment start dates, UTC | Separate wearers |
| --- | --- |
| Aug 29 | 241a, 241b |
| Sep 1–2 | 244a, 245a |
| Sep 12 | 255b, 255c |
| Sep 16 | 259a, 259b |

No partial dates or alternative annotations. Exclude all other tags,
including double deployments 248 and 250 per [#164](../../theories/failed/two-tags.md)
and [S164F](../../SOURCES.md#s164f-double-deployments). Use published
wearer assignments independent of our forecast. [#401](../../theories/failed/norway-pair-separation.md)
warns these animals may be far apart. No assumed reception, independent
individuals across dates or direct paths.

At every B minute boundary t with depth ≥20 m use A's latest boundary
u 30 to <90 s earlier. Require five complete preceding baseline minutes
on each grid with finite strokes, binary buzz starts and finite depths
through its boundary. A's last two BUZZ_pres flags must be 01 (recent)
or 10 (older). Zero allows continuing clicks. For scoring require three
complete subsequent baseline B minutes with finite boundary depths.
Report losses by class. A hit requires both total ascent and total
descent ≥10 m over those three signed steps, as in #508.

## Fixed comparison and failure

Use [#570](../peak_order.py) standardized logistic fits (training moments,
sum of negative log likelihood plus five times squared slope norm).
H sees B's depth, five signed depth changes, five stroke counts, five
flags and backtracking in its last three minutes. C adds the equivalent
A history except the two defining flags, absolute depth gap and lag.
Estimate q, the probability of recent, from C features. F adds
log(1.5) × (recent − q) to C log odds. Score natural log loss per
window, average within experiment then equally across experiments.

Inconclusive if any experiment has <20 windows, <3 hits or lacks either
class. Otherwise retire unless F saves ≥.001 nats against both H and C
and beats C in ≥3 experiments. Require positive gain over C after each
group omission, at both ±20 s A clock shifts (rebuild and refit), and
upper tail ≤.05 against 1,999 independent circular rotations of recent
within direction and UTC half hour, identity allowed, q fixed, add one,
NumPy default_rng(508). Failed robustness means inconclusive. Even a
pass is a candidate only.

To distinguish a bad effect size from a bad direction, bound the best
possible saving over C for **any** common nonnegative coefficient on
recent − q by convex log loss on these same forecasts. This hindsight
check cannot promote a result. Show backtracking before A (B minutes
t−7 to t−4, when covered), and gains without ongoing backtracking in
B's last three minutes. Mask future values, list misses, recount from
source locators independently and report sensitivity to all four groups.

Run python3 -I experiments/buzz-retrace/score.py INPUT.Rdata CASES.csv
and check.py with the same arguments. Keep data external. Test any survivor
on new synchronized pairs with measured arrivals and prey.
