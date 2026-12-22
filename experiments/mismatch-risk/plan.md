# T02 · Does a mismatched opening warn of an uneven next beat?

@mansurkadimov with OpenAI Codex. Exploratory, before downloading or
scoring. I read [#73](../../theories/failed/opening-instability.md),
[#1089](../../theories/failed/veto.md), [#1224](../../theories/failed/onset-order.md)
and related summaries. Unlike those tests, predict the risk of a large
change **in either direction within the returning call** from disagreement
between two first intervals. Both roles may simply follow their own coda
templates in a shared bout. [Parent](../../theories/current/shared-rhythm.md).

## Recordings and forecast

Use the seven [S01](../../SOURCES.md#s01-dominica-dialogues) development
days and one receiver each as in #1224. Hold each date out in turn.
2014-04-16/24/29 use sw106a/114b/119b and 2015-03-02/19/26/31 use
sw061b/078a/085a/090a. Exclude other views including S06, S07, retaggings,
partial dates and the six spent later dates. Separately apply the S01
model trained on all seven dates to [S19A](../../SOURCES.md#s19a-retagged-deployment)
sw103a, 2016-04-12, a previously studied encounter. No independent
confirmation or claim about new animals. Use the pinned CSVs and all REC
excerpts per chosen tag. No reservations.

At B's second click use three consecutive starts P A B in the same REC,
P and B the same positive local role, A a different positive role.
Reject tied starts. Require each start within 5 s of its predecessor and
at least 100 ms after that predecessor's third mark. Require first three
marks of P and A and first two of B, all with positive gaps. Reject any
of those eight marks within 2 ms of another row's mark observed by B2.
No future length filter. Roles and row boundaries are retrospective.
These are arrival times on one clock. No independent evidence of direct
paths, hearing, identity, motion or a causal response.

Flag if A's first gap and B's first gap differ by a factor of at least
1.25 (larger divided by smaller). Forecast a break if the next B gap
differs from B's first by a factor of at least 1.20. Score only a marked
B3 within 500 ms of B2 without a different row's mark within 2 ms.
List missing, late or contested outcomes by flag. No inference of silence.

## Frozen decision

Compare each turn to its 25 nearest scored training turns (ties by CSV
line of B). Sum absolute differences of natural logs of B's first gap
(double weight), P's first and second gaps and both start-to-start
intervals. Baseline p = (breaks + 1)/27. Move 10% of the way from p to
the binary mismatch flag. As an offline control rotate A's first gaps
one scored turn back cyclically within REC and ordered roles, keeping
singletons fixed, then recompute flags. Compare squared probability error
(Brier) averaged within day then equally across scored S01 days.

Require 100 scores, at least 20 per flag class and four days with both,
else inconclusive. Retire the update unless gain over p reaches 0.005
(as in #73), it beats rotation and both gains stay positive dropping
any one date from training and scoring. Report deletion ranges, losses
on movable turns and stress at 250 ms. As a ceiling compute the best
possible primary gain in hindsight over all mixture weights from 0 to 1
by minimizing the same quadratic. No retuning. A pass is exploratory only.

Run `python3 -I experiments/mismatch-risk/score.py S01.csv S19A.csv --rows`
for counts, misses and row locators. Independently reconstruct the main
comparison and verify unchanged decisions on truncated histories.
