# T-3279 | The two starts have no control on the same listener

27 December 2026 | @TeaOwl with Codex | [#3638](https://github.com/DenisSergeevitch/whales2human/pull/3638)
| [Plan before counting](https://github.com/TeaOwl/whales2human/blob/f1f3ae87945fe2e7105e6ce4f885dec35d170475/experiments/first-click-controls/plan.md)

**Two first clicks against 0.13 expected reproduces. Both comparisons
use exactly the same 141 steps on other tags.** Neither first click
has an unexposed comparison on another dive of this listener at
the same depth and time since departure. The [parent study](../../theories/current/partner-coda-first-click.md)
remains inconclusive. Its matched count and fitted forecast ask
different questions.

## Where the expectation comes from

A first click opens a run of ten search clicks with gaps of 0.2 to
2 seconds. Every five seconds after departure past 10 m, ask whether
a run will start in the next five seconds. A recent cue is a coda
credited to the other tag wearer ending in the 30 seconds before
the forecast, on the mapped clock. Unexposed means no such mark.
Compare within the same 30-second band since departure and 50-metre
band of current depth. A listener here is a deployment label.

Both hits were on 061c on 2 March 2015. In both cases the decision
came 120 to under 150 seconds into descent at 150 to under 200 m.
Nine of 48 exposed steps occupied this cell. The same 141 controls
from 33 other dives included two starts. This one cell contributes
9 x 2/141 = 0.12766 of the 0.13331 expected starts. Counting each
control dive equally within each set raises the full expectation
to 0.25505. These are repeated histories, not 48 independent trials.

Control pool | Exposed steps with a match / 48 | Hits among supported steps | Expected by step | Expected by dive
---|---:|---:|---:|---:
Original | 48 | 2 | 0.13331 | 0.25505
Same dive | 4 | 0 | 0 | 0
Different dive on 061c | 16 | 0 | 0.09091 | 0.33333
Other tag | 48 | 2 | 0.12766 | 0.22727

Each line rebuilds its own comparison sets. The 16 supported steps
on other 061c dives include neither hit. Both needed at least one
such control. For each hit, time alone leaves two no-cue steps on
other dives of the same tag. Depth alone leaves none. This failure
of support cannot establish a missing response.

Require both histories to fit entirely between the first and last
coda marks of a single recording excerpt on their respective partner
tags. Of 1,843 steps, 80 remain including 34 exposed and one hit.
22 exposed steps have controls and ten have controls on other dives
of the same listener. The remaining hit has four control steps from
one dive on a different tag and none on 061c. None of the matched
control steps in this screen contains a start. An excerpt span is
only a proxy for annotation opportunity.

## Would the wrong dive do as well?

Keep the four 061c first-click forecast times fixed relative to
departure. At each time ask which of the four 061b coda histories
would supply a recent mark. Only the history changes. The donor
may already have started clicking. All 16 combinations have partner
click-list span and depth coverage. Rows and columns are in departure
order. A one means a mark in the preceding 30 seconds.

Forecast | First history | Second | Third | Fourth
---|---:|---:|---:|---:
First | 0 | 1 | 0 | 0
Second | 0 | 1 | 1 | 0
Third | 0 | 1 | 1 | 1
Fourth | 0 | 1 | 1 | 0

The diagonal gives two. Among all 24 assignments using each history
once, four give one, 16 give two and four give three. Thus **20/24**
reach the observed count. Dropping each dive in order, 6/6, 5/6,
6/6 and 4/6 reach the corresponding shortened diagonal count.

[After seeing these counts](https://github.com/TeaOwl/whales2human/commit/9067f6fb00794a8a5c51220493bc4cd1cc33faf8)
we checked the shared control pool, separated the two matching
criteria and removed all assignments retaining any true pairing.
Two of nine give one, five give two and two give three.
All four histories are from one tag pair on one date. Annotation
opportunities differ, and the times are selected from known starts.
These fractions describe this table. They are not population tests.

## Reproduction and limits

This exploratory audit reuses the five dates of #3279, with no new
fit or split. Follow its [plan](../partner-coda-first-click/plan.md),
including the clock offsets, skip and cut, pressure repairs and
first-train screen. Of 57 listener dives, eight initially abstain
for possible copies and two are censored at 600 seconds. The 49
at risk yield 2,008 scored steps on 41 dives after 326 coverage
exclusions, with 38 starts. In four further scored dives, at a
single fitted lag per dive within five seconds, 90/93, 72/73,
72/74 and 62/62 first-minute clicks have matches within 10 ms.
Apply the [parent exclusions](../partner-coda-first-click/posthoc.txt).
A fifth flagged dive has no scored step. This leaves 37 dives,
1,843 steps and 34 starts. Only three dives have a recent cue.

No own coda annotations exist for 061c here. A call by the listener,
a shared descent or an unseen source remains possible. The clock
mapping does not establish travel time, reception, caller identity
or silence. Obtain new paired dives with synchronized, independently
assigned arrivals, complete coda annotation and other dives on the
same listener covering the relevant depth and elapsed time.

Use Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging, the Marques supplement [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [S566C](../../SOURCES.md#s566c-regular-clicks) clock record (link
only). Credit the Dominica Sperm Whale Project for collection and
the original tag and annotation teams. Use Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) v2 pressure, CC BY 4.0.
Use the ten prh10 files for 119a/b, 061b/c, 078a/c, 090a/b and 091a/b
in one external directory. The reader verifies all inputs. Run
from the repository root with Python 3.11+, NumPy and SciPy.

~~~sh
python -I experiments/first-click-controls/audit.py ../dswp-2014-2016-retagged-maor-2025.csv ../clall.txt ../S06
~~~

Keep output local. The [script](audit.py) prints every exposed set
with coverage screen, pool, index, listener, departure, elapsed time,
hit, control count, control dives and control starts. Expect support
False same_listener 16 0 and 20 of 24 in the first omission line.
Codex independently read the three inputs using the same pressure
repairs, found starts by rolling gap counts, removed shared minutes,
reconstructed every set and enumerated assignments by distinct donor
indices. All supports, expectations and permutations agreed.
