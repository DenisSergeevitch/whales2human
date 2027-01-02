# T-2619 · Could the second row have been under way?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit before scoring.

Closest is [T-2619](../../../theories/current/slow-click-answers.md), sharing **all 56 recordings on 47 dates** in [cases.csv](../cases.csv). Where the second row begins after the first row is recognisable, a beat and direction measured **before the first click of A** that predict B's listed onset better than the opposite phase would favour continuation through missed clicks over a fresh start.

## Why revisit these recordings?

I read the [guide](../../../theories/current/slow-click-summary.md), T-2038, the
[plan](../plan.md), published counts (18 against 15.4), date keys and code,
including the backward search in [after.py](../after.py) that moved 34% of
beginnings using fainter clicks and the *eventual* pace. I have not examined
individual click histories or scored these comparisons. [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338)
audits copies on Norwegian tags. No shared recordings. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PRs supplied no independent paired observations for this test.

This is a test of the timing of the **listed** rows. First clicks alone
could be cues, but how many of the 18 allow a response to an observable
five-click pattern? The original detector uses later marks to delimit and
rank rows. Its onset is not when that pattern was available. Nor need
the first listed click begin a new run.

## One spent set, no training or reservations

Use the [pinned tables](inputs.sha256) at bac1ad04c8 and the 2022, 2023
and 2024 Parquets of [T-2986](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
only for the case keys. [S-AEONL](../../../SOURCES.md#s-aeonl-aeon-slow-clicks)
and [S-AEON](../../../SOURCES.md#s-aeon-aeon-recordings) are the same
16 kHz four-channel Northeast Channel sound from UNH and JASCO via NOAA.
@abarsegov's T-2038 tables, @NikitaZhidkov's T-2619 cases and @lemonleks's
clicks are views of one event. AMAR511, 700 and 370 respectively.
No raw sound. The [register](../../../tools/encounter-register.md) lacks
these views. Join by exact recording UTC stamp, offset zero, no inter-tag
drift. Keep all views together by UTC date, join any crossing midnight,
exclude uncertain dates. A recording starts at second 0. Keep one primary
opportunity per date, earliest case by stamp even if it fails. Also report
all files for reconciliation. Weeks begin Monday UTC. Males may recur.

## Frozen counts

1. Rebuild the parent from the three seasons of T-2038. Sort published
   bouts by begin, ties in file order. Retain the first and then only
   bearings more than 15° circular from all retained ones. Require two or
   more and first onset ≥10 s. Verify the case keys. Recount any pair
   ≤60 s apart, excluding pairs with both endpoints less than 8 s apart
   and absolute log gap ratio below .02. Then use **only the first two**
   A, B with that same test. No fallback to a later pair. Tabulate also
   B at or before A's listed end. The one-minute deadline stays A onset
   plus 60 s throughout.
2. Check T-2986 recording fit ≥70%, full coverage through deadline by
   integer seconds and both onsets inside the file. Otherwise abstain on
   the prefix comparison. Use floating point seconds as stored. Apply
   [lander.directions](../../adeon/lander.py) to the published rounded
   values (norm of x,y,up strictly within .12 of 1, loud >11.8 dB, alike
   >.4), remove flagged echoes. Use the corrected T-2986 bearing directly,
   no heights, speeds or old bearing joins ([faults](../../../tools/known-faults.md)).
   Match each listed onset by exactly one remaining click within .006 s
   (centisecond table plus rounding margin). Require their bearings >15°
   apart. Report failures separately. A direction is anonymous. Even
   separated bearings cannot exclude a moving source or a reflection.
3. For each anchor use its own first-click bearing, never the eventual
   mean. Within <6° group adjacent clicks with gaps ≤.7 s, as in
   [slow.py](../../slow-listeners/slow.py). Take group start time, keep
   span <.6 s, loudest click low >.55 (earlier wins ties), preceding
   and following groups separated from it by >2.5 s end to start.
   Treat a missing neighbour as infinitely distant but require the right
   isolation window observed. Round no times. Start at the group beginning
   at the anchor click, else abstain. Follow through gaps ≤20 s until
   the first larger one. At each prefix of ≥5 groups take gaps strictly
   between 3.5 and 9 s. Require ≥4 such gaps and at least half the total.
   Their geometric median (exp of median log) must lie strictly between
   4.3 and 8 s. For each log gap subtract median log gap in its ±2
   neighbourhood of retained gaps including itself, truncated at ends.
   RMS of residuals clipped to ±.4 must be <.12. This is a fixed-direction
   version of T-2038 without later grid competition. Take first passing
   prefix only. Decision time D is **floor(last group end + 2.5) + 1**
   seconds, to cover both isolation and the detector's per-second noise.
   Require D ≤ deadline. This replays archived marks, not a live detector.
   Verify by truncating the click stream strictly before D.
4. Primary timing count among first-pair hits is D + .5 < B onset ≤
   deadline, versus using A onset alone. Report B ≤ D, within the .5 s
   guard, and those unresolved. Require a recognisable B prefix by file
   end as an outcome check, separately. Flag B starting 0 to .5 s inclusive
   after **any** A prefix group start and withhold that hit. The guard
   addresses known masking, not a bound on travel time. Also count
   B ≤ A + 4 × 3.5 s directly from the parent, the most optimistic
   four qualifying intervals even without isolation. With direct paths
   to one receiver a response via B cannot beat direct arrival. Clock,
   filtering and multipath error are unbounded here. D measures evidence
   at the recorder, not when a whale recognised anything.
5. For **all** matched first-pair hits, also separately for survivors,
   search for B history before A and again before D where D < B.
   Sweep every integer bearing from −180 to 179 on the same prefix
   strictly before cutoff. Use the group rule above, admitting only groups
   whose decision time is strictly before cutoff. In each direction
   take the last three groups only, last within 20 s of cutoff. Both gaps
   must be strictly 4.3–8 s and differ by <.12 in absolute log ratio.
   Predict from their mean period p, last time t. Retain predictions
   within <6° of the B anchor for scoring only. Use most recent t, then
   smallest log discrepancy then smallest grid angle. Count B within
   .1p of a projected beat versus within .1p of the halfway point
   (circular distance of (B−t)/p to integer vs half-integer). This holds
   fixed B's history, elapsed time window, recording, company and the
   actual A and B marks. No triple means unknown, never a fresh start.
   A tie or loss fails to favour continuation. Call an excess persuasive
   only with one-sided exact fair-sign tail ≤.05 over discordant first
   dates, also after dropping each week. The phase control assumes
   exchangeability, not guaranteed under detector selection.
6. Can masking manufacture the appearance? For each first A and first B
   independently take its entire anchored group sequence from step 3
   through file end or first >20 s break. Require ≥11 groups, first ten
   gaps between successive groups (i.e. ten intervals for 11 marks) all
   strictly 4.3–8 s, first five passing and full row passing. Keep the
   direction fixed. Delete group four alone, then groups four through
   six (a stress test spanning three beats). Compare with no deletion.
   Split again at gaps >20 s. A false later start means the first segment
   with a passing prefix starts after the deleted block, with no passing
   segment before. Count losses separately. Apply step 5's phase test with
   the first three groups directly, forecasting the artificial start.
   These within-row deletions measure a failure mode on real clicks, not
   the frequency of acoustic masking. Compare by date, never count the
   masks as extra encounters.

## What could this study detect?

One early B can disprove availability of a completed five-click cue
for that case. No direction of effect is inferred for missing starts.
For phase even five unanimous independent discordances give only 1/32
one-sided, four give 1/16. At least six across six weeks would be
sufficient if unanimous, with probability .8^6 = .262 at an 80% win
rate for six such dates. A missing week can make even that impossible.
The 18 any-pair hits are an upper bound before quality and history cuts.
No absent response, causal gain, fresh-start rate or Listener check can
be established from these outcome-selected files. A real forecast needs
unselected encounters with continuous independent B observations and
measured arrivals. Do not tune on misses.

Run `python3 -I experiments/slow-answers/prefix/audit.py DIRECTORY` with
Python 3.12 and DuckDB 1.4.3. Print per-recording exclusions and counts
above. Recount key timing comparisons independently from source tables.

### Implementation details fixed before scoring, 27 December

Use the parent centisecond A and B clocks for deadlines, onset cuts and
phase, actual matched times for grouping. Score D on a file truncated
strictly before the deadline (so a late prefix is unavailable). For the
B check and the deletion controls use the file through its integer length,
accept D up to that length inclusive. For masks require recording fit
and a unique anchor for the row under test, independently of the partner
and deadline, with right isolation observed. Repeat the onset audit with
the old clock alone (14 s bound), and show the result without each week.
No pseudocounts. Unresolved prefix comparisons remain in the denominator
as unknowns. Keep matched hits in the pre-A history analysis even if
the A prefix fails. Check pre-D history only when D exists and B is later.

### After the score, 27 December · diagnostics only

Eight of 16 date-first hits had B by D. The only eligible mask split
after three deletions. The five later cases had no prior triple. I then
looked at [heard.csv](../heard.csv) for these cases, including the 26.9 s
shift on 12 August 2022 and the jitter shares. No new vote or refitting.

* Cross-tabulate **all** first-pair hits with the published T-2619
  [jitter check](../../../theories/current/slow-click-answers.md#tried-to-break-it).
  Use the published per-caller rounded shares strictly below .25 for both
  first directions (lookup by recording and onset formatted to one decimal).
  Report B onset minus its listed earlier_s against unchanged D. That
  extension uses future information and leaves A fixed deliberately.
* Check how many B starts precede the actual fifth group, the last group of
  the first passing prefix, and D. This isolates delay due to waiting
  for isolation from delay due to the sequence itself.
* A shorter loss at B's leading edge can also move an onset. For every
  first-pair hit with both prefixes available, drop just B's first group
  and replay the remaining anchored groups, keeping bearing fixed.
  Compare to dropping the group halfway between first and second (none
  by construction, identical to intact). Count newly late cases, losses,
  and shifts beyond the original one-minute deadline. No claim about
  how often A physically causes this. Check separately whether any A
  prefix click actually arrived 0–.5 s before B.
