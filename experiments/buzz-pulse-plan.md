# Does the timing of a feeding buzz predict a brief pulse of swimming?

@the-big-clack with Codex · 2026-12-22 · [T01](../theories/current/dive-intention.md)

A brief pursuit or repositioning might interrupt a steady stroke rhythm.
Predict a local peak on tag B more often when A's feeding buzz started
in the later of two minutes. Both classes have a mark, so general
foraging activity alone may be less useful. Shared prey or dive phase
and B's own changing effort could still explain a difference.

Exploratory. Read prior results including [peak order](../theories/failed/peak-order.md),
[effort shift](../theories/failed/effort-shift.md) and [buzz timing](../theories/failed/buzz-travel-order.md)
on these data, no new endpoint scored. Here the effort increase must
reverse within a minute regardless of depth. No reservation or new animals.

Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) at 0a36e4c7
with ledger SHA-256. Hold out each whole 2019 deployment in turn, fit
on the other three. Bind all views, both directions and overnight rows.

| UTC deployment group | mtab wearers, full available series |
| --- | --- |
| Aug 29 | 241a/b |
| Sep 1–2 | 244a/245a |
| Sep 12 | 255b/c |
| Sep 16 | 259a/b |

No partial dates, excerpts, other tags, earlier releases or reannotations.
Exclude double tags 248 and 250 per [S164F](../SOURCES.md#s164f-double-deployments).
Use study wearer assignments independent of timing. No assertion of
independent individuals across deployments, continuous attachment,
arrival, hearing or causal order. Keep only complete baseline minutes.

At UTC B minute boundary t use A's latest minute end u at least 30 s
earlier and less than 90 s earlier. Require five consecutive baseline
minutes before each boundary with finite fluken, binary BUZZ_pres and
finite depth_first through the boundary. B depth at t ≥20 m.
Require A's last two flags 01 (recent) or 10 (older). A zero allows
ongoing clicks. Record subsequent losses by class. Score with two
finite baseline B stroke counts from t. First must exceed both the
preceding and following minute by ≥2 strokes for a hit (avoid a
single-count fluctuation). Count every eligible boundary.

Fit standardized logistic regression with summed log loss + 5 times
sum of squared slopes, free intercept. H uses five B counts, five
flags, current depth and five signed minute depth changes. C adds
the same A features except the two defining flags, absolute depth
difference and lag. Fit q=P(recent|C features) similarly. Add
log(1.5) × (recent − q) to C log odds, a moderate fixed effect.
Score Brier loss averaged within deployment then equally across four.
Inconclusive below 20 decisions, either class missing or fewer than
3 hits in any deployment. Otherwise retire unless saving ≥.001 over
both H and C and beating C on ≥3 deployments. Candidate also requires
gain over C after every deletion of a scored group and upper tail
≤.05 vs 1,999 independent cyclic rotations of recent within sorted
(direction, UTC half hour) blocks including identity, fixed q, NumPy
default_rng(570), add one. Otherwise inconclusive.

Report raw rates before A (center B minute t−4, flanks −5 and −3,
minutes indexed by start), already rising B (last > penultimate),
subset without that rise, ±20 s A clock stresses rebuilding folds,
and individual misses. Verify future masking and independently
reconstruct opportunities and hits. Run python3 -I experiments/buzz_pulse.py
on the external Supplementary_data.Rdata path with an external CSV
output for locators, probabilities and errors. Seek new synchronized
pairs with prey and received sound measurements before interpreting gains.

## Timing correction after scoring

Primary H/C/F .089251/.094643/.094793, retire. The planned prior peak
(27/319 recent vs 39/319 older) ends at t−180 s. A's window may
start at t−205 s, leaving up to 25 s overlap. Keep it and additionally
check t−5 as center with flanks −6 and −4, requiring that sixth minute
baseline with finite strokes. This diagnostic ends at t−240 s. No refit
or change of verdict. Implement separately in the independent recount.
