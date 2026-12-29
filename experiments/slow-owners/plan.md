# Can the same male account for both sides of an apparent answer?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit before scoring

On the same sw19_241a/b encounter (Norway, 29–30 August 2019) as
[T-2648](../click-imprint/paths.md) and [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338),
a distinct reply would have to survive assigning **both** the leading and
following marks consistently throughout the lists, even when a male's
next click appears only on the other recorder. The latter case escapes a
near-copy screen. I expect at least one of the four targets to require a
different producer from its cue under a two-wearer spacing constraint.
One coherent assignment putting all eight cue–target pairs on the same
source would refute that necessity. This tests identification, not whether
the whales communicated.

## What was known

I read the [guide](../../theories/current/slow-click-summary.md),
[T-2619](../../theories/current/slow-click-answers.md), T-2648's
[attribution](../click-imprint/attribution.md) and [ship clocks](../click-imprint/pings.md),
the [earlier negative forecast](../../theories/failed/slow-ascent.md),
LOG, SOURCES, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8077534054).
Known before this plan are #3338's code, 8/86 vs 3.41%, four b→a targets,
two near later b marks, the +2.98 point screened margin and clock and shift
failures. I checked input structure, hashes and note availability, not event
times or assignments. No AEON data or other PR's reserved outcomes.

* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem,
  Miller and Isojunno OSF g698z v1, CC BY 4.0, original 3S field and audit
  teams. Use the event table at uncompressed byte 527381899 (zero based),
  ind 29/30, label SC, RC, BUZZ, SON and finite sfromtot, plus note.
  Pin compressed bytes 243200000–244999999 inclusive (SHA-256
  8201014026dd9b04eb07ca4de622aef71ab68217b4f055bec4341e4365e7ba83).
  Raw deflate from slice byte 38493, skip 355995 decoded bytes. Require
  agreement using two different 32 KiB initial dictionaries (00, ff).
  Check against OSF's full-file digest in the ledger via metadata. No
  archive code or full archive download.
* Independently of cross-tag timing, 33 SC notes read TAGGED WHALE
  on sw09_141a (day 141 of 2009, a separate descriptive check only).
  Count exact case-insensitive trimmed labels, sort starts and report
  minimum adjacent gap and violations of the spacing below. No identity,
  channel calibration or fitted parameter transfers from that tag. On 241
  there are 364 slc notes and one slc c- maybe nf. Keep that mark, flag its
  rank and repeat forbidding wearer credit there. No direct label on 241.
* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et al.
  study data 0a36e4c7, Supplementary_data.Rdata, ledger SHA-256, link only.
  mtab ind, datetime, depth_first on both tags. All views including
  S164F, S300F, S429C and midnight stay in one spent group, no fitting,
  holdout or independent date. Neither tag is in the launch register.
  The [fault list](../../tools/known-faults.md) flags sonar, missing buzzes
  on other tags and an unsafe baseline flag. Use no baseline flag, model
  state, S429C rows or BUZZ_pres. Include exposure, match recent sonar.
  [Field data](../../theories/failed/norway-pair-separation.md) support two
  animals moving together, not uninterrupted attachment or known range.

## Rebuild the decisions

Copy the [#3338 rule](https://github.com/Waland2/whales2human/blob/6ab4dd7ee53b3e344852620615cec863f2ed853c/experiments/slow-reply-copies/plan.md)
in both directions. Use seconds since a's UTC epoch 1567067566.040627,
add 4230 to b acoustic times. Round times to nearest microsecond, ties
to even. Use half-open windows. At m = 4230 + 60j for j = 3..1250
inclusive require two finite preceding depths strictly before m on each
tag, latest age ≤61 s, spacing 60 ± .01 s. Predict every two seconds
from m through m+58. Skip if target list has SC in [t−14,t) or sender
list SC in [t−2,t). Cue if sender SC in [t−4,t−2), otherwise control.
Use the last cue mark in ties or multiples. For each cue require controls
≥10 s away in that minute and direction matching sender SC count capped
at two in [t−64,t−4), receiver SC presence in [t−64,t−14), and presence
of each RC, BUZZ and SON start on each tag in [t−60,t). Match all such
controls equally, then average equally over matched cues. This holds both
prior depth histories fixed. It cannot match within-minute movement.
Controls can come later. Verify cutoff by deleting later observations and
inserting a target exactly at t. Count the first listed target SC in
[t,t+10), even if later disallowed. Reproduce the raw and retrospective
screen (any sender SC within 1.5 s of that target, inclusive). Missing
marks are not silence. Repeat raw with sender SC shifted +60 s without
wrapping, and repeat decisions and assignment with the early ship line
on b acoustics, adding .114388 + (.853096−.114388)(x−31714)/38070 at
nominal x. Depth grid stays nominal as in #3338. No shift for attribution
of the decoy. Print losses, misses, target ranks and shared uses.

## One history across windows

This is a constructive counterexample search, not localization. Work
retrospectively on **all** SC marks in [4346,79299.5) on the common
clock covering all histories and outcomes. Collapse exact same-list ties
only for source assignment. Keep distinct cross-list marks distinct even
if close. A solution needing no shared detection suffices to challenge
a universal reading. Failure cannot exclude unmodelled copies or echoes.

1. Interpolate each pressure series linearly at its own clock times over
   the span, including the bracketing knots. Use depth as given (constant
   common vertical datum), parallel vertical lines separated horizontally
   by 300 m, the scale of .2 s travel at 1500 m/s. Check every segment
   against 5 m/s as in [T-2648](../click-imprint/paths-plan.md). For each
   recorded arrival r on tag i, candidate source j is at its receiver,
   with emission e solving e = r − distance(j(e),i(r))/1500. For a local
   source e=r. Iterate from r 12 times, require residual <1 microsecond.
   Use actual pressure samples also after issue only to audit feasibility.
   No bearing, level, detectability, exact clock, acceleration, filtering
   or propagation measurements. Treat each listed mark as a direct path
   on its recorder. The unlisted arrival need not have been marked.
2. Allow a or b or unresolved per distinct mark. Enforce at least 2.2 s
   between emissions by the same wearer (the 199c minimum in T-2648, a
   stress assumption, not a law). Minimize unresolved marks globally.
   They get no credit and imply no silence. Report if a complete two-source
   history fails. Repeat with the maybe-nf row forced unresolved. Report
   the minimum changes away from the listing tag among minimum-loss fits.
3. On those same minimum-loss fits, separately force each successful
   cue–target edge to have the **same named** wearer, then all edges
   simultaneously. Also force all successful cues to keep the sender name
   in that simultaneous test. Report extra losses, changed names and
   actual gaps. Test whether any hit necessarily has both listed names
   by trying to deny either name. If no complete fit, distinguish this
   from identification. Unresolved rows may not witness a same-source edge.
4. For fixed forecasts count credit only if cue and target both have
   their listed owners, control only if its target does. Compute min and
   max net percentage points jointly (sum weights on reused targets,
   one assignment everywhere) at minimum unresolved count. Also give
   the counts and margin on the simultaneous same-source witness. No
   retraining, selection or moving a tick after attribution. Enumerate
   components connected by possible spacing conflicts or successful
   forecast edges. Minimize losses then changes, with a,b,unresolved
   in chronological order for residual ties. Recount against direct
   scans and independently check the witness against every spacing.
   A named causal response additionally needs independently identified
   emitters, verified arrival before issue and no earlier action. Abstain
   without them. The calculated credit is an optimistic catalogue audit.

One encounter gives at best 1/2 for even a unanimous one-sided sign test
and no information after its omission. One forced switch is the smallest
decisive identification result under the model. No power to reject a
biological response or advance Listener. Report limits even if no switch
is forced. Replay with python3 -I experiments/slow-owners/score.py D
on the pinned range and pressure file in D outside the checkout.
