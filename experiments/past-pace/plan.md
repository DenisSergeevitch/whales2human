# Can each role's last solo predict its duration in an overlap?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory study under [shared rhythm](../../theories/current/shared-rhythm.md).
Codex proposed the comparisons and will implement and check them.
In [#4016](https://github.com/DenisSergeevitch/whales2human/pull/4016)
fixed click templates sometimes failed under a single variable speed.
[@abarsegov's review](https://github.com/DenisSergeevitch/whales2human/pull/4016#issuecomment-8123322757)
and [audit](https://github.com/abarsegov/whales2human/blob/69c9432993ba01357f004d194792345b15ddb778/experiments/solo-history.md)
found previous solo calls for both roles in 283 of 454 overlaps.
Refreshing a template freely after any solo left two failing blocks
out of 74, both on one date. Can we **specify** a duration before
either onset and distinguish a poor forecast from a constraint imposed
by running the two durations on one clock?

I know these data, support counts, #4016 and its
[placement control](https://github.com/DenisSergeevitch/whales2human/pull/4016#issuecomment-8123617652)
by @crimeacs. I have not scored the forecasts or their compatibility.
Nearby calls can have similar durations [even without overlap](../../theories/failed/rubato-overlap.md).
[Agreement at entry](../../theories/failed/tempo-news.md) leaves open
what happens between onset and completion. Here we condition on the
two calls being marked and ask about their full first-to-last spans.
There is no identified listener, response horizon or hearing claim.

## Which histories

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the retagged
CSV at aab40e2, SHA256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Reuse the joint panel from #4016. No clock offsets, fitted quantities,
training split or independent dates. S01 and other views of the same
encounters are outside this study. Each listed tag is a date group
except that sw090a and sw091b count as one together.

```
sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b
sw097a sw100b sw103a sw115b sw133a sw134a
```

* Number CSV rows from header 1. Work only within each nonblank
  Tag, REC and Bout. Require numeric Whale, Focal 1 (A) or 0 (B),
  nonempty guy_coda_type, integer nClicks from 3 through 41,
  first n−1 ICIs each ≥.015 seconds, remaining slots blank or zero.
  Read TsTo plus cumulative ICIs as exact decimal seconds. Ignore Duration.
  A role is the local (Focal, Whale), a form the count and type.
* In each block take all A,B pairs with distinct Whale and strictly
  positive overlap between first-to-last spans. Discard a pair if any
  two marks across it differ by ≤2 ms. Keep every remaining pair in
  a block if two such pairs there share at least one role and form
  together. Count repeated rows across pairs as in #4016.
* A solo has no positive overlap with **any other eligible row** in
  its block, even within role or before the pair screens. Freeze the
  history immediately before the earlier onset of the pair. Each role's
  prediction p is the measured duration of its last solo ending strictly
  before then, breaking tied ends by higher row number. Abstain if
  either history is missing. A prior onset still open at the cutoff
  can veto solo status without disclosing its future end. Grant an
  eligible onset stream and role assignments. We could issue p for
  every role at once. Current overlap, eligibility and role selection
  are retrospective. Neither current count nor current type enters p.
  Missing calls, shared marks, echoes, time of flight and local label
  errors remain possible. Solo is a property of annotations.

## Does shrinking the difference help specifically in overlaps?

Let d be the observed duration and r = pA/pB. Score each role's
|log(d/p)| and the absolute error predicting y = log(dA/dB) with
x = log r, x/2, zero or −x (own history, halfway to equality,
equality, swapped histories). Use natural logs. The ratio removes
any common multiplicative stretch. A change of form can also change
duration. We forecast durations. Click rates would require counts.

For each usable overlap take its two predicting solos as a comparison
pair if the gap from first ending to second starting is ≤3 seconds.
Freeze fresh forecasts for that pair by the same rule strictly before
its earlier start. Require both forecasts. Measure the halfway saving
S = |y−x| − |y−x/2| for each pair with its own history. First average
overlaps reusing the same comparison pair, then comparison pairs
within date, then dates equally. I predict positive mean S for overlaps
and a mean paired S(overlap) − S(solos) ≥ log(1.01), with both means
strictly positive after dropping each date. One percent is a practical
benchmark below the 3% allowance below. Any missed criterion fails
this prediction. With fewer than 20 distinct comparison pairs or
fewer than three date groups the test is inconclusive. The control
checks ordinary reversion towards
equality. Selection, serial dependence and changes of form or setting
could still explain an advantage.

## When does a common change of speed rule out the forecast?

Use only the endpoints of each predicted overlap. Allow ±δ per current
endpoint, δ = 2 ms, keeping histories fixed. Give each pair free
onsets and a common instantaneous speed between u and Ku, inclusive,
for any u > 0 and K = 2. Each p may independently stretch by a factor
in [1/q,q], q = 1.03, motivated by the [post hoc allowance in #4016](https://github.com/DenisSergeevitch/whales2human/pull/4016#issuecomment-8123886901).
These are sensitivity scales. This model drops all internal constraints
and tests the specific forecasts, so results cannot be substituted
for #4016's joint block fits.

Divide the speed by u. For adjusted spans of lengths a,b overlapping
by h, their integrated speed ratio is (C+X)/(C+Y). C ranges from h to
Kh, X from a−h to K(a−h), Y from b−h to K(b−h). Minimize by shrinking
A and widening B by δ at each end. With these spans take

```
L = min(a/(Kb−(K−1)h), (a+(K−1)h)/(Kb)).
```

The maximum U is the reciprocal of the minimum with roles reversed.
Prove attainability throughout [L,U]. Fit iff this interval meets
[r/q²,rq²], including ties. Report the minimum required q as
sqrt(max(1,L/r,r/U)). Repeat with separate speeds sharing u and K
by putting h = 0 in both bounds. Count failures already present
there separately from those introduced by the common speed.

Following @crimeacs, keep each rhythm intact and slide the later onset
uniformly inside the earlier span. Keep the earlier role and onset,
forecasts and panel fixed. Reapply only the 2 ms duplicate screen.
With A at zero the allowed B offsets t start in (0,dA) if A led,
otherwise (−dB,0). Remove closed intervals of radius 2 ms around
every difference of A and B within-call mark times. Compute exactly
the fraction f of remaining **length** that fails the shared fit.
For the lower bound put R = rq² and use the shrunken A and widened B.
Failure L > R requires

```
h > T = max(Kb−a/R, KRb−a)/(K−1).
```

All offsets satisfy this if T < 0, none if T ≥ min(a,b).
Otherwise intersect with (T−dB,dA−T). Union with the reverse
failure using swapped roles, reciprocal r and negated offset.
Exclude zero-length support from placement scoring and count it.

I predict that real positions reduce failure by at least 10 percentage
points among position-sensitive pairs (0 < f < 1). Average f minus
observed failure over such pairs within each date, then equally over
dates. Require ≥.10 overall and >0 after dropping each date, otherwise
the prediction fails. With fewer than 20 sensitive pairs or fewer
than three date groups the test is inconclusive. Also show all
positions including constant
decisions. This size threshold asks for a substantial placement
difference. Uniform offsets are a geometric reference with no model
of natural entry times, third calls or dependent overlaps.

## Checks

Report distinct rows, blocks, supporting dates, exclusions, date
breakdowns and ranges omitting each contributing date. Use equal
date averages for forecast scores and report raw fit counts. Compare
the two predictions separately. No joint decision, discovery or stage
change. Repeat the fit and placement summaries singly with q = 1,
δ = 0 or 5 ms, K = 1.5, and keeping only pairs where neither member
overlaps any third eligible row. Repeat the forecast errors and
compatibility using the latest earlier solo matching each current
form, separately for the main type and decision_tree_coda_type
throughout. This last comparison grants future form information.
Verify the bounds by direct corner enumeration and the offset
integrals by partitioning at change points. Check prefix forecasts,
ties, limiting cases and known panel counts before interpretation.
