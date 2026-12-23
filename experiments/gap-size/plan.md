# T02 · Predict the size of the next first-gap change (2026-12-22)

Exploratory, one frozen rule. Before downloading S01, read the repository
summaries, including #73 (binary within-A change), #637 (intervening start),
#781 (even reference), #26 (overlap), and screened 239 open PR titles
including #3 (opening), #65 (direction), #950 and #1243. No new sample
or reservation claimed. No own draft. No outcomes computed for this rule.

Use only Sharma et al. S01 CSV SHA256
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
One view per development date, preferring a view with documented activity
in #26, alphabetical when possible. Each row is a whole evaluation group.

| Date | Keep all REC segments of | Other views excluded |
|---|---|---|
|2014-04-16|sw106a|sw106b|
|2014-04-24|sw114b|sw114a|
|2014-04-29|sw119a|sw119b|
|2015-03-02|sw061b|none|
|2015-03-19|sw078a|sw078b,c|
|2015-03-26|sw085a|none|
|2015-03-31|sw090a|sw090b|

No fitting or tuning. Seven separate date tests with no information
carried between them. Drop other dates (including six spent F04), unknown
dates, all reannotations, excerpts and other sensors. Repeated whales
(e.g. Fork) preclude population inference. Anonymous roles only.

At role 2 (A) click two on the recorder, take the immediately preceding
start before A in exact REC, requiring role 1 (B). Require B's last two
starts and A's prior start all within 30 s before A, all three first gaps
complete before A starts. Exclude tied relevant starts and any other start
from A onset through decision inclusive. Reject possible immediate copies
if B started within 1 s of A and first gaps differ by <=2 ms. Use only
first gaps in ms. Take the next role 1 start after decision, even with
other voices in between. Censor if missing within 10 s, tied, or <100 ms
after decision. No silence inference. One forecast per B-to-A transition.
Report repeated target rows. Invalid first gaps invalidate that REC.

Target Y = absolute difference between next and latest B first gaps.
H = absolute change between B's two preceding first gaps. Rival shared
rhythm C = .75 H + .25 |previous A gap - latest B gap|.
Test F = .75 H + .25 |current A gap - latest B gap|. A bigger discrepancy
should predict a bigger change. The stale cue C controls local style
and generic averaging. Also compare .75 H + .25 times the discrepancy
using current A gaps rotated one issued scored row forward within REC
(wrap, retain singletons), a diagnostic only. No causal inference.

Score mean absolute error per date, then equal date mean. Require >=4
scored dates and >=30 cases else inconclusive. Retire if F does not
beat both H and C by >=1 ms each on average (a small practical margin).
Candidate only if also beating rotation and both primary gains stay
positive on deleting any date, otherwise inconclusive. Report date
deletion ranges, individual misses and independent arithmetic recount.
Run python3 -I experiments/gap-size/score.py INPUT.csv from repo root.
