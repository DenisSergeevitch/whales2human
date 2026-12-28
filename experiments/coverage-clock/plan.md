# Must clocks agree across files to trust a gap correction?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory follow-up with a new clock test, before measuring it.**
[#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
left one conclusion conditional on the clock continuing across
second-recorder files. Of four testable breaks in a fixed list due
only to a gap over ten seconds, one would close in every permitted
placement of a second-recorder mark. Requiring a single B file
discarded that bracket. Here we retain the observations and let
the timing offset change. The sharp tolerance for a clock jump,
shared-click tests and coverage calculations below have not yet
been computed. No new encounter, caller or listener, no prediction
of an animal's behavior. Evidence becomes available retrospectively.

## Prior evidence and decision

We know that [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
found shared search clicks and two recording clock breaks.
[#488](../../theories/current/coda-clock.md) failed to recover coda
openings from consecutive detections in the search-click list. Do
not use that list as a second coda detector. Other studies use
[shared trains](../../theories/current/click-maker.md) or
[clocks from codas](https://github.com/DenisSergeevitch/whales2human/pull/3278)
to ask who emitted clicks. [#3895](https://github.com/DenisSergeevitch/whales2human/pull/3895)
concerns joint controls on hypothetical wrong clocks.
[#3751](https://github.com/DenisSergeevitch/whales2human/pull/3751)
reported limited receiver coverage after projecting surface calls
to search dives. [#2044](https://github.com/DenisSergeevitch/whales2human/pull/2044)
and [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)
warn that blank portions of one list can conceal other calls.

**Primary prediction.** On the pair carrying the #4224 join, allowing
arbitrarily large relative clock jumps between consecutive B recording
files will still force the same mark to close the same gap. Failure
includes an inconsistent model on that pair, unbounded timing
uncertainty or any allowed time outside the closing range. Report the
least necessary clock allowance and largest safe jump separately.
Test the different question of how much independent timing agreement
the click lists supply across these files. Do not equate compatible
clocks with a proved event identity.

**Second prediction.** At least one valid, unlinked B start whose
possible times contain no raw A row will be clearly outside the
two search-click lists' simultaneous first-to-last spans. Zero
defeats this prediction. Missing clock information, missing spans
and partial overlap are separate outcomes, never evidence of silence.
These are support diagnostics on the available lists, not estimates
of actual recording hours or of missed calls.

## Pinned sources and split

Use each calendar day in the reused S19A panel exactly once, all
aliases and recordings grouped. No held-out split. Read the
following SHA-256 versions as supplied, converting CRLF to LF
only for the three project files. Use the versions at the
[base commit](https://github.com/DenisSergeevitch/whales2human/tree/8a6462053c893fe3c08c12a0df9985b96a492feb)
if the project inputs have changed. No source events or identities
in the result files.

| Input | SHA-256 |
| --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), clall.txt | `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` |
| [#3074](../../tools/coda-pairs.md) tools/coda-pairs.csv | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| tools/encounters.csv | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| tools/known-faults.csv | `bf51fcded58fedd8fbe03d40b0628480685e44817da5c7deda8a7e6edbc75270` |

Credit Assayag, Gero, Paradise and Diamant for S19A and Tiago A.
Marques for the analysis supplement providing S429C. The Dominica
Sperm Whale Project collected these recordings. The views can share
errors and acoustic signals. Original terms apply. No redistribution.

## Reconstruct the reference case without reading individual outcomes

* Use the first S19A view of each register date as A. Among the
  remaining S19A views take the one with the most S19A links to A,
  ties by lexical tag order, even on dates with no links. Resolve
  suffixes by unique tag ending. No B means no pair. Record all 14
  dates and eight pairs in denominators. Do not pool any views.
* Order rows by exact TsTo and source line counting the header as
  line one. Keep all A rows of unique onset with numeric Focal
  0 or 1. Break at removals, REC changes and gaps strictly over
  10 seconds. Retain singletons. Require 2,888 rows in 221 blocks
  and 1,278 changes. Use role only for panel membership and this
  check. For A and B validate a unique onset on that tag and integer
  nClicks 3–41 with every numbered gap through nClicks−1 present
  and at least .015 s. B needs no role. Use the corresponding
  recording suffixes and thresholds in s06-skipped-seconds of the
  [fault register](../../tools/known-faults.md) to exclude starts
  and S429C marks at or after either documented clock break,
  without changing the fixed block definitions.
* A candidate anchor is a valid pre-break #3074 pair with part=0,
  both endpoint degrees one among all links on this tag pair,
  A retained. Remove every candidate in any order inversion. Count
  362 surviving anchors. For the new global clock calculations use
  **all** these anchors for the pair, with no pruning based on fit.
* To locate the original case, use consecutive anchors spanning
  different A blocks and satisfying |dA−dB| ≤ 0.4 + dB/50000 for
  anchor spacings dA,dB. Allow B file changes. Require 32 such
  brackets with 152 interior B records. For each valid pre-break
  interior B time t intersect the intervals
  `a + (t−b) ± (0.4 + |t−b|/50000)` from the two anchors (a,b).
  Require positive width strictly between the A anchors. Find
  consecutive raw retained A times x,y in this bracket from the
  same REC with y−x > 10. The entire interval of a direct bridging
  mark must be in [y−10,x+10]. Require exactly one such mark over
  four such breaks. A mismatch stops the new test. Neither S01 nor
  clock corrections from another device enter this reconstruction.

## A sharp sensitivity calculation

On each ordered B list, number runs of the exact REC string,
including changes on unqualified rows. A recurring file name starts
a new run. An observation at B time t has A time

    t + D(t) + e,    |e| ≤ p.

Use p = .2 s, drift d = 1/50000. The relative offset D between
two observations may change by at most d times elapsed B time
plus s times the number of intervening B file changes. Equivalently
allow the stated drift within and between files plus one relative
jump of magnitude at most s at each change. The A time scale is
fixed. Changes within a B file beyond this bound, or unmodeled A
clock errors, can defeat this scenario. Do not assume a direction
for path or picking error. No joint whale-motion restriction.
This is a test of a clock law for observations, not the physical
source of a step. Keep the target mark free to move outside its
old bracket when the clock restrictions change.

1. For each pair with anchors derive and evaluate the smallest
   per-observation p required with s = 0 and with unlimited jumps.
   At p = .2 find the least feasible s, including the case no finite
   jump works. Prove necessity and sufficiency using all pairs of
   offsets and an extension between the observed times. Pairwise
   tests between consecutive anchors alone need not suffice.
2. Bound the direct bridging mark's time using all anchor
   constraints at s = 0 and unrestricted s and give the sharp range
   of s for which a model exists and the entire possible time
   interval is still inside [y−10,x+10]. Include exact equality as
   closing. If no anchor in that B run can bound a time under
   unrestricted jumps, report unbounded. Recalculate for p = .4
   and after removing each surviving anchor in turn, retaining the
   target selected at baseline. Report counts and changes, no
   event times. Verify extremal feasibility by another implementation
   using forward and backward propagation. Test synthetic clocks
   with a planted jump, incompatible local decisions, an unsupported
   file and an exact threshold.

## How much timing information do the search-click lists add?

Use the S429C `tag` and `sss` columns only. Map the S19A suffix
to `sw` plus the register's two-digit year, underscore and suffix.
Use the Dominica alias from the clicks-134a correction in known
faults if applicable. Exclude the copied list under clicks-243a if
applicable. Require both streams. Retain sorted unique pre-break
times. Restrict candidate trains to eight consecutive detections with
all seven gaps from .25 to 2 s inclusive, avoiding rapid sequences
with known coverage problems. These are signal patterns, with no
assignment to animals. The list times are assumed on the same
respective clocks as the S19A observations only for this check.

Search over the full retained lists **without** an offset from codas.
Accept two trains if the range of their eight paired time differences
is at most .004 s. Require reciprocal uniqueness across eligible
trains in the two lists. Greedily keep disjoint hits by increasing
B first time, then A first time, reusing no detection on either tag.
As a decoy reverse the order of the seven B gaps within every train
while keeping its original first time and detection indices. Rerun
matching and uniqueness separately. Report both counts, dates and
the ranges after omitting one date. Check a second matching
implementation by an independently indexed subset of time differences.
No significance test on overlapping trains.

For pairs admitting the zero-jump law at p = .2, compare the A
time of the first detection of each retained train to the interval
from all coda anchors at the B first time, with the same p and d.
Also check the anchors and all eight times of *all* selected hits
jointly. A recognized pattern can be spurious or have different
path limits. A disagreement cannot by itself identify a clock error.

For the direct-bridge pair, a positive local timing check requires
at least one such real train wholly before the earlier of the two
reference anchors and one wholly after the later anchor on both
clocks, each train entirely within 3,600 seconds of its respective
anchor on both clocks. Require joint consistency of these local
trains with the anchors and more local trains than in the reversed
control. Otherwise report no local confirmation. Even two consistent
trains cannot rule out a temporary discontinuity or prove a shared
hardware clock. No use of S429C to pick favorable coda matches.

## Unrepresented starts and span coverage

Consider all valid pre-break B starts in the selected pairs without
**any** #3074 link to A. For each at s = 0 and p = .2, classify
lack of usable anchors or fit separately. For a finite time interval
require the whole interval at nonnegative A time and strictly before
the A cutoff if one is specified, else mark clock range uncertain.
Among those usable, count a start as unrepresented only when **no**
raw A onset, even a discarded or role-free one, lies in the closed
interval. Do not assume that a missing link means an absent start.

Define a tag's span by its first and last retained S429C times
inclusive, requiring at least two distinct times. Missing spans
stay separate. For a usable B start and A time interval,

* **inside** requires B inside its span and the entire A interval
  inside A's span,
* **outside** means B outside its span or the A interval disjoint
  from A's span,
* **uncertain** covers the remaining partial intersections.

Report these counts among usable and among unrepresented starts,
with deletion of one register encounter at a time. Repeat with
unrestricted jumps, counting unbounded projections separately.
Spans contain long gaps and can end long before recordings stop.
An unrepresented mark can be spurious, split, reflected or from a
different acoustic setting. Absence of either list is never evidence
that a whale was silent. Give a construction showing why shared
misses beyond observed spans remain unbounded.
