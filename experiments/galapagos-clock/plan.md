# Can adding the missing clocks give enough matched dive forecasts?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory design audit**, before counting matched windows or vowel
pairs. [T-1655](../../theories/failed/day-talk.md#what-would-settle-it)
by @kateryna-che proposes using coda times to ask who flukes up to dive
in the next five minutes beyond the state already seen. Its day-level
scores stay as published. Test a narrower question about *recorded group
events*. Do these schedules even admit enough disjoint comparisons for
a prespecified change in the odds? Separate a shortage of unlike calls
from a shortage of comparable outcomes, granting the most helpful clocks
possible. See [listener](../../theories/current/listener-summary.md)
and [power](../../theories/current/chance-summary.md).

## Material already seen

Reconstruct both sides from the two pinned CSVs. Checked hashes, headers,
first rows, dates, missing-field counts and the nominal time grid. Read
the [day analysis](../day-talk/day_talk.py), [hour analysis](../afternoon-gathering/afternoon.py),
[hygiene screen](../../tools/corpus-hygiene.md), authors' source notes
and [time processing](https://github.com/anaeguiguren/SpermWhales_Fear/blob/b0f9a9f638680af946a1e3c9b7933016a9f0c66c/R/Scripts/2_Prep_Data_For_Analysis.R).
No source rows to publish.

- [S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš,
  `codasp.galapagos.20260423.csv`, SHA-256
  `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
  Of 687 calls 313 have no whole-coda vowel label.
- [S1645E](../../SOURCES.md#s1645e-galapagos-group-behaviour), Ana
  Eguiguren, Luke Rendell, Elizabeth Zwamborn, Isabel Fernandez-McAuley
  and Hal Whitehead, `Data/Processed_Data/summary_5min_behavioural_state.csv`,
  SHA-256 `1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18`.
  The source uses local Pacific/Galapagos clock times in the R script.

Reuse one spent 2023 field season. Take **all** shared calendar dates,
February 15–17, 20–23, March 22–24, April 5, 8–13 and April 29 to May 4.
Behaviour alone adds February 13, 18, 19 and April 23, 28. No train/test
split or independent sample. Do not infer local time from coda number.
Assume equal date labels align in the main calculation, then drop even
that constraint in one upper bound. Dates may share whales and conditions.
A common day does not establish overlap of recordings or groups.

## Best possible matching under these rules

1. Each call has one plus its number of nonempty ICI1 to ICI25 fields
   clicks. Retain exact `autovbycoda` a and i. Pair one of each at the
   same click count on the same date, each call used once at most.
   Initially let even possible echoes, duplicates and short gaps count.
   Acoustic supply per day is the sum over counts of the smaller label
   total. Sensitivity matching the hygiene concerns: before filtering by
   label, discard every row with a gap below 0.015 seconds and **both**
   members of every same-date same-count pair whose corresponding gaps
   all differ by at most 0.002 seconds (decimal comparisons).
2. For each Date and nominal interval_start use all rows, once together.
   Check starts on the five-minute grid and interval_end exactly five
   minutes later. Use maximum Ad like [T-2543](../../theories/current/afternoon-gathering.md),
   whether any Behaviour.state contains Soc like T-1655, and whether
   **any** fluke_ups is positive. If all states NA, state is unknown.
   Require numeric Ad and fluke_ups throughout. A zero means no positive
   **entry**. No inference of effort, silence, continuous watching or
   even that an actual dive did or did not occur.
3. Put the cue's assumed final arrival in [t,t+5) minutes. Issue at
   t+5, granting both the label and the current bin summary then. Require
   known state in that bin, no positive fluke entry there and a recorded
   next bin starting exactly t+5 on the same day. Score a positive entry
   in [t+5,t+10) versus a zero entry. A pair needs different outcomes,
   equal cue-bin maximum adults and Soc indicator, cue starts 10 to 60
   minutes apart inclusive on the same day. Use each five-minute bin
   in **any role** once at most. This controls nearby time, coarse activity
   and visible size, and screens for an ongoing mark. A common dive cycle,
   visibility, group change or an action already begun could still drive
   the result. Cue-bin state may be measured after the call.
4. Maximize the number of disjoint discordant pairs per day by a scan
   keeping occupied future bins. Verify primary maxima separately by
   binary optimization with one variable per candidate pair and at most
   one selected pair per bin. The lesser of this maximum and the acoustic
   supply is the day's cap. Any eligible call can be placed in any cue
   bin that day. Ignore unused calls, travel times, detection, source,
   overlap, synchronization and all constraints on order. Thus even the
   sign of each match can be chosen either way. This hindsight assignment
   bounds a count. It must never be used to fit or test a response.

Report counts by day, leave out the largest day (earliest tie), and
cap at one per day. Separately vary one rule at a time: remove click
matching, remove adult and state matching (also allow unknown), shorten
the time limit to 30 minutes, or allow positive cue entries. Also guard
against information crossing t+5 by requiring all Date.time.ended.f
in the cue bin ≤ t+5 and all Date.time.began.f in the next bin ≥ t+5.
These fields lack a full dictionary. This guard does not certify coverage.
Finally give unlimited acoustic supply on the shared dates, then all 28
dates, retaining the main behaviour rules.

## What could this study detect?

A deliberately strong benchmark is that in 65% of discordant pairs
the positive entry follows i, versus 50% under no advantage (odds
13 to 7 against even). Fix this direction only as a challenge, motivated
by the weak tendency toward less next-day socialising after i-rich days
in T-1655. That observation predicts neither a dive nor a five-minute
effect. Give the sign test independent trials, perfect classification,
a fixed number of pairs and no information outside their signs. No
individual caller, listener, role, movement or arrival is identified
in either table. This is conditional planning, with **no test of a
whale effect** and no assertion of independence in the field.

At size 5% put all rejection mass on the highest counts of positive
signs, randomizing at the boundary to spend exactly 5%. Compute by
binomial probabilities the minimum n for 80% power and the best power
at the matched cap. If the latter is below 80%, clocks alone cannot
supply that sign experiment on these records. Otherwise feasibility
stays open. Also show 60% and 75% as context only. No other decision
or selection among checks. If short, identify what extra recording
or annotation is needed before trying a prospective test.
