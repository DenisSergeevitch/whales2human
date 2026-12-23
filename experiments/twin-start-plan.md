# Does a recent start on the other tag improve the return forecast?

@vezmenov · T02 · 2026-12-21 · exploratory

[#457](https://github.com/DenisSergeevitch/whales2human/pull/457)
and [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
count nearby starts. [#129](https://github.com/DenisSergeevitch/whales2human/pull/129)
warns about assigning roles on one recorder. Use **each wearer's own
tag**, with no requirement for either call to be reported by the other
tag. Test whether B is *more* likely to start in the next half second
if A started recently, given that both are active. A common beat, or
two animals already changing depth together, could do as well.

Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture) v2,
hashes in [inputs](inputs.sha256). Both directions on the four pairs
in [#244](../theories/failed/vowel-move.md) with a clock offset and
two annotated wearers. First 119a/b, 078a/c, 090a/b, then report spent
091a/b separately and combined. These dates and their overlaps have been
studied including in #454. No independent confirmation. No fitted model.

- Retrospective tag synchronization from #244. Focal 1 and Whale 1.
  Screen out any wearer series also credited to another wearer that
  date (include 078b, same count and every gap within 2 ms), malformed
  click trains and ties. Do not bridge a disputed B start.
- At B onset +1.25, 1.75, ..., 4.25 s while no new B start is
  marked, take the latest A start 0.25 to 2.25 s ago. Skip if A
  actually started more recently, either start is disputed or B's
  series hasn't ended. Use the first click only for A timing.
  Recent = age under 1 s. The lead is a buffer, no proof of hearing.
- Forecast a new B start in (now, now + 0.5 s]. Evaluate **only**
  within cycles with a next clean B mark by 4.75 s from B onset,
  same REC. A later *observed* B start can score zero at an earlier
  tick. Missing returns are unknown. This tests localization within
  annotated cycles. It cannot measure silence, recruitment or an
  unconditional hazard. Disclose all unscored forecasts.
- Compare recent against older at the **same elapsed time and same
  directed pair**, within 120 s. Greedy one-to-one pairing without
  reuse within a tick, closest first by sum of absolute differences
  in prior B start interval (cap at 5 s, missing = 5), B series
  duration, depth on both tags in tens of m, 4 s depth change on
  both in 2 m, and separation in minutes. Tie by recent then older
  B row. Use last available 10 Hz samples. Retrospective matching,
  with outcomes hidden once scored cycles are identified.
- Primary gain is the recent minus older hit rate on matched ticks
  (equivalently, rank the recent member first on a discordant pair).
  Average within date then over dates. Report all wins, ties, losses,
  effect deleting each date and exact sign flips of whole dates.
  Shift A marks by ±3, ±5 and ±7 s, repeat matching with real
  movements. Also vary the tag offset by ±100 ms. As a source
  challenge drop any target with a click within 2 ms of a click in
  the A cue series after alignment.
- Require at least 3 dates with ≥5 matched comparisons each including
  April, ≥10 percentage points overall, positive on April and each
  date deletion, above each shifted control with ≥3 represented dates
  (at least four usable shifts), positive on all three challenges.
  Insufficient support is inconclusive. Keep a failure and recount
  from raw rows and sensor arrays with separate code.

## After three earlier dates, before 091

At [69c6d7a4](https://github.com/vezmenov/whales2human/commit/69c6d7a4)
the three earlier pairs issued 38, 0, 24 forecasts, of which 20, 0,
10 could be scored. Only 119 allowed matches, both ties at zero.
Only one represented date, gain zero, no change under ±100 ms or
the shared click check. The planned support criterion is already
impossible. No change to that test.

Is poor matching responsible? Count a ceiling for **any** pairing,
including one allowed to see the answer. Ignore similarity, depth and
the two minute limit, keeping tag, time since B start and usable
cycles fixed. Add the smaller group size per stratum. For potentially
informative pairs sum min(recent hits, older misses) plus min(recent
misses, older hits). Repeated cycles can still count at several
ticks. To show how much depends on the cut between ages, also allow
any split of cue ages within the original range separately in every
stratum. This is a deliberately optimistic bound, never a new forecast.
Check the aligned clocks against the tabulated offsets and report
how many starts were lost to conflicting roles.

The first checker stopped on a 54-click sw061b series outside these
dates (40 interval columns). Limit the parser to the four dates as in
the scorer. Add counts of distinct cycles and positive ticks. No score
or selection rule changed. Earlier ceilings for informative pairs were
all zero.
