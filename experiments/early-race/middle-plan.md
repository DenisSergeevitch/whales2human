# How different must solo and joint starters be?

Performed by: @weals-theater (with OpenAI Codex)

Exploratory extension of [the repaired T-3462 audit](plan.md) after
[@vivogf's check](https://github.com/DenisSergeevitch/whales2human/pull/4977#issuecomment-8185846802)
and [#4985](https://github.com/DenisSergeevitch/whales2human/pull/4985).
Their per-window early minima with and without fixed conditional delays
are known. Use the same 13 spent dates, two S19A repairs (accumulated
or S01 onsets), readers, eligibility and rates. Hold raw W and C delay
CDFs F and G fixed, w=F(15), c=G(15), probability k=wc of both
starting, d=w+c−k of at least one mark. Stop on zero d or k. Allow
different couplings across windows. Require the three expectations
simultaneously, with 41 early joined C wins, 100 joined total, 326 plain.
No new animal, identity, coherent timeline or test set is claimed.

## Sensitivity

Bound the total variation distance of each starter's delay law, in
each solo or joint status, from its original conditional distribution
F/w or G/c by ε. For a side with finite mass a, a set of times of
raw probability x can contribute at most

    H(a,x) = min(k,x,kx/a + ε min(k,a−k))

to the both-start status. For g=G(3), try to show a sharp per-window
lower bound on conditional early C wins,

    max over 0≤u≤3 of [g−H(c,g−G(u))−H(w,F(u))] / d.

Check ε=0 and 1 against @vivogf's endpoints. Use outward integer
enclosures of rates as in the [narrow test](plan.md). Search ε in
[0,1] by bisection, aiming to bracket the early threshold to .001.
Bound maxima using endpoints and the chord remainder on constant-rate
segments, refining as needed. Exclude if the summed lower bound exceeds
41. An upper bound alone does not establish a simultaneous fit.

## Attainment

Order W times from earliest to latest. Order C times through 3 s
from latest to earliest, then later times in increasing order. Allocate
joint mass H(a,x) to each prefix of raw mass x in these orders, solo
the rest. Let X and Y be the resulting joint sub-CDFs in time order
for W and C. Ties in the lower-bound argument go to W. Check for zero
finite tie mass before claiming an actual construction.

In the joint status use ranks on [0,k]. Set z=Y(3). Choose
q=min(z,B+b) for b=0 or .05, with B an upper enclosure of max(Y−X)
through 3 s. Send C ranks [0,q) to W ranks [k−q,k), [q,z) to
[0,z−q). For low total send the first p of [z,k) to [k−q−p,k−q)
and the rest to [z−q,k−q−p), with p=min(k−z,max(0,D−q)).
For high total send the first h there to [k−q−h,k−q), the rest to
[z−q,k−q−h), h=max(0,min(k−z,k−q−z−A)). All maps translate.
D and A bound Y−X and X−Y above, respectively, on [3,15].
Add solo C wins, then divide by d.

Seek strict enclosures on either side of all three targets near the
early threshold, or at ε=1 if needed. Allow separate low/high total
choices by arm first. Also test a single rule using only the two
curves, with the same mixture weights in all windows and no arm flag.
Try constant choices and both directions of thresholds at distinct
values of F or G at .25, .5, 1, 2, 3, 5, 10 or 15 s. Allow only
certified separations. Require all eight sign patterns around the
three targets for the corresponding existence claim, for each reader
and repair. Otherwise report unresolved. No map may use the window's
winner or time. Fitting weights to these known aggregate counts is
descriptive. It cannot show that a whale responded.
