# T-158 · Can a returning tag wearer separate two partners from two days?

2027-01-02. @691354-sudo with OpenAI Codex. Exploratory support audit
fixed locally before matching. No response outcomes to be scored here.

[Same or different caller](../../theories/current/partner-switch.md) looked
within deployments on seven dates. [Three-tag history](../../theories/current/three-tag-history.md)
found no two credited senders to one receiver on 19 March 2015. The same
encounter and all the earlier development dates are reused. The new question
is whether pooling by **listed wearer across deployments**, including spent
dates, actually adds a comparison that cannot equally be a date contrast.
See [address guide](../../theories/current/address-summary.md). A wearer
returning with both partners on two dates with comparable openings could
separate these explanations in principle. Two different partners on two
different dates alone cannot. I saw the guides, earlier counts, date and
wearer rosters, file headers and examples. No new or reserved sample.

## Candidate future question and decision
For each recipient B and two particular senders P,Q, is a listed B coda start
more frequent in (0,5] seconds after the third click of P than Q, or vice versa,
at similar openings and recent B activity? A direction learned on one day
would have to recur on a second day against a date-only comparison.
This audit tests only a necessary condition before considering any responses:
at least one same-day, different-sender match for the same B,P,Q on each
of two dates. A match on one day would break complete date confounding but
not show repeatability. If no such two-day contrast exists, report insufficient
support. Do not fit a model, count five-second returns or interpret absence.
No power, causal, hearing, identity or species claim. A pass would still
require independent source assignment, coverage, movement and a new test plan.

## Data

[Dominica Sperm Whale Project / Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment),
all 3,933 entries. Use GitHub release aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93.
Input hashes below (project files from 162d399dd001ef08fb5adb3f58dd2e982496e8d0).
Read S19A from outside this tree. CSV lines start at 2 including the header.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  tools/coda-pairs.csv
16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21  tools/encounters.csv
cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494  experiments/s19a-rows/rows.csv
6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2  tools/shared-clicks.csv
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee  experiments/behaviour-labels/deployments.csv
```

Use all 14 S19A dates from the encounter register (tag suffix after sw),
not mixed-format Date or TagOnTime. Hold all views, including S01/S82R
copies, together. No training or validation split. Per tag require exactly
one positive IDN on rows with Focal=1, excluding 9999, and one consistent
name on those rows. Name labels the tag wearer even on other rows. Never
infer a sender from Whale or use absent credit as zero.

## From roster to comparison
1. As an optimistic design ceiling, on each day take all ordered pairs of
distinct named wearers with S19A tags, regardless of simultaneity. Count days
with two possible partners per B and B,P,Q triples recurring on two dates.
2. Build undirected connected components from all [#3074](../../tools/coda-pairs.md)
S19A links. Exclude components with a partial link or a repeated tag, then any
unknown wearer or missing Focal, then no wearer credit or conflicting credits.
One focal row A and each nonfocal B in that component give one directed
candidate per recipient, never two for one recipient. Both labels are
retrospective. These **permissive** candidates are a ceiling given these links
and role rules, before any timing or quality cut. For each B count candidate
dates and senders, dates with two senders, and recurring B,P,Q. As a sensitivity
count potential B,P,Q in a deliberately optimistic reassignment: in any simple
component with all known wearers, let ANY of its tags be the source, ignoring
Focal, but require distinct components for two sources on B. No new links.
3. **Screened** candidates require every row of the component to avoid the
#4592 rows.csv list and either endpoint of #2524 S19A shared-click links.
Require nClicks from 3 to 41 and the first nClicks-1 ICI values finite and
>=.015 s. Require [first click, last click] using TsTo + cumulative ICIs
inside the [on,off) #1632 interval on its own tag. Reject a call crossing
the documented skip (078c 16346 s, 091a 6432 s). We use no inter-tag or
cross-skip elapsed time. Agreement check: first two gaps on each view differ
from B's by <=.002 s each, a prefix version of #158. No raw path or attachment
validation. Drop a whole component from the quality screen if any view fails
the row checks. Report losses. Omitted clicks and echoes may still pass.
4. For each B and unordered pair of different senders compare all distinct
cue pairs, first without any cut on rhythm, then requiring the first two
intervals on B to differ by <=.050 s each, per #3753. Count within one day
and across different days separately. Also require comparable prior history:
latest earlier Focal=1 start on B's tag by TsTo (ties use lower line), age
1–30 s at cue onset, clean by step 3 row checks, same side of any skip, last
click strictly earlier than cue onset minus .002 s. Require age difference
<=2 s. This is a permissive history screen, no additional overlap, movement,
spacing, or bout filter. A cross-date match cannot control for day.
Report pair counts plus maximum number of matches with neither cue reused
per B, sender pair and date pair using bipartite matching. Do not sum maxima
as independent samples. Report deletion of each contributing day. Repeat
within-day support without any quality or history screen using step 2.
5. For each B measure how much sender information survives arbitrary day
effects: count independent extra indicator columns for sender after including
one per day on the directed candidates (permissive and screened). Equivalently
number of sender vertices minus number of connected components in that B's
bipartite day–sender graph. Compare to simply counting distinct senders minus
one. Check a synthetic change of sender within day earns one extra column
and changing only across days earns zero. Repeat independently from source.

Run python3.14 -I experiments/partner-identity/audit.py PATH_TO_S19A_CSV.
No source tables included. Uncertainty here is structural: report the relaxed
ceilings, direction counts and day deletions rather than treating linked rows
as independent observations.
