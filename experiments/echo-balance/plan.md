# Can the same history match support opposite readings of a Gulf descent?

2 January 2027 · T-4386 · @weals-theater with OpenAI Codex · exploratory audit

On @Tenischev's [same Gulf encounters](../../discoveries/down-after-a-call.md)
the three nearest comparison moments left +.103 but the comparison
requested by @siriusfreak with at least as much ascent and quiet left
+.031. The latter went further on both measures. Can we **match the
two means exactly inside each encounter**, and is the sign of the net
sinking difference then fixed over all such matches? A reversal at the
same support and balance would separate dependence on reference choice
from a sign that every balanced reference must preserve. This differs
from learning a forecast in [#4387](../../theories/failed/gulf-phase.md),
reversing time [#4397](../echo-mirror/README.md) or matching individual
surface proxies [#5740](../../theories/current/surface-controls.md).
See the [listener guide](../../theories/current/listener-summary.md).

I read the source schema, known file dates, parent rule, code, scores
and previous studies. No new observations, training, test reservation or
translation check. Resolve support and reference sensitivity only.
An exact match on averages can mix dissimilar moments. It cannot
eliminate ordinary dive phase, loss of clicks or motion towards the
recorder. No identified sender or listener. The acoustic distinction
is the selected call midpoint versus a shifted clock. No claim that
controls contain no other calls. Caller selection and echo fitting
are retrospective. We do not interpret an absent listener effect.

## Inventory

Use [group-turns](../group-turns/) at
`4bde9582d304ed41fab9e1171fd87b1887cb230a`. Read the three listed
files in each directory. SHA-256 in order encounters, moments, pieces.

- [new](../group-turns/new/encounters.csv), 73 encounters, primary.
  `2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58`
  `7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0`
  `58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa`
- [known](../group-turns/known/encounters.csv), 87, descriptive comparison.
  `f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed`
  `f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de`
  `372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285`

Each encounter file names the recording, selected moment and deployment.
Use all rows separately by panel. No combined estimate or independence
claim. Within each panel join encounters sharing any UTC date touched by
clock ± 2 hours transitively, enclosing the source's 140 minutes. Reject
S9 at or after 2020-04-02. No longitude or location fields.
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI. Only public derived tables, no raw audio.

## Calculation

1. Copy [#4386 rules 4 and 5](../group-turns/plan.md) and its
   [phase check](../group-turns/phase_turn.py). Keep moment 0 and all
   other whole=1 offsets on the three-minute grid −48 to −15 and
   +15 to +54 minutes inclusive. Require a whole 0 and at least five
   whole controls. Use the published net at each moment m, the signed
   excess of sinking over rising pieces divided by total pieces + 3
   over (m+360,m+1080] seconds. Verify the counts against the pieces
   and the published net to 0.000051. Preserve the printed net for
   scoring. For history use the same fraction unrounded on (m−900,m]
   and the count of all pieces on (m−360,m]. Sink at way ≥ .3 ms/s,
   rise at ≤ −.3. Times are the printed piece centres at the recorder.
2. Reproduce the equal-encounter mean of call net less uniform mean
   over all controls. Repeat on controls with both history values ≤ the
   call's (allow 1e−9 on the fraction as in #4386), dropping empty sets.
   Expect the published differences +.115 and +.031 on 73 and 59
   primary encounters, to .001. Otherwise stop and investigate.
3. Assign each whole control nonnegative weight, sum one, demanding
   weighted means of both history variables equal to the call's exactly.
   No outcome enters feasibility. Abstain outside this convex hull. Among
   feasible weights minimize and maximize call net minus control mean
   separately per encounter. Use exact rational arithmetic on all
   linearly independent supports of size one to three. If more weights
   are positive, a linear dependence allowing movement to a boundary
   without worsening the objective exists. Report a witness for each
   extreme (first by support size then ascending offsets on ties).
4. Average the limits over feasible encounters equally. On this same
   panel give the all-control estimate. Also show the strict estimate
   on its eligible intersection and both the uniform and balanced
   results there. Count unsupported calls, exact single matches,
   positive, negative and zero-covering ranges. Diagnose support
   separately on pre-call offsets only and post-call offsets only,
   and give the uniform contrast for unsupported encounters.
5. A positive sign under every match requires the lower bound above
   zero in the primary panel and after dropping each linked date group
   and each deployment in turn. Report when positive and negative
   signs are both attainable, and all deletion ranges. Require at
   least two contributing date groups and two deployments for a verdict.
   These are sensitivity limits, not confidence intervals. Check for
   a second implementation using linear programming with all moments
   at once, plus synthetic outside, unique and reversible cases.
   Run `python3 -I experiments/echo-balance/analysis.py` from the root
   with SciPy. No optimization over a reserved recording.
