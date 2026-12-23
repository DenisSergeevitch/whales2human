# Do the three remaining pause warnings survive a time-varying alignment?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
[T02](../theories/current/shared-rhythm.md) timing audit. No new
encounters, fit to return outcomes or claim of hearing.

[PR #469](https://github.com/DenisSergeevitch/whales2human/pull/469)
by @vezmenov at `1f09904e` found 552 warnings exclusive to the other
recorder. In 549 the purported cue resembles the preceding call on the
forecast recorder. We have read its plan, code and results, including
the three exceptions (2076/2362, 2078/2364 and 2362/2076), their ages,
and their disappearance at −5 ms. We have worked with these tables
before. [#297](../theories/current/pair-range.md) reports a linear
trend in arrival differences on 090a/b over 7.94 h. We have not
re-estimated these warning times from other calls.

**Prediction.** No original exception survives alignment from other
calls. One surviving tick with the same cue row defeats that prediction.
New warnings would defeat the broader claim that alignment removes
all such cases. The alternative is a real two-source pause. Clock
drift, changing propagation, duplicated marks and a shared schedule
can all mimic it. We test robustness of the input, without changing
the published loss comparison.

1. Reconstruct the tick population from [Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment)
   `aab40e2` alone. See [#469's scorer](https://github.com/vezmenov/whales2human/blob/1f09904efd9585544b82a1afbbaa98b1edc23acb/experiments/two_tag_pause.py).
   Use [#244](../theories/failed/vowel-move.md) offsets in ms:
   119a/b −1870161, 078a/c −2466838, 090a/b −1449715, 091a/b
   −2000202, second minus first. Report previously scored 091
   separately. Focal row = wearer label. Omit nonpositive intervals.
   Require B's next marked start on the same REC within 60 s. Count
   ticks at 0.25 s steps through 5 s after B's end, strictly before
   restart, within both annotation spans. Outcome: marked B start
   in the next 0.25 s including right edge. #469 reports no missing
   sensor samples inside; no movement data or model refit here.
2. Latest visible click from position two onward, breaking ties by
   smaller CSV line, warns at age [0.25, 2) s. Compare wearer rows on
   A to nonwearer rows on B. Exclusive means A warns and local does
   not. As in #469, remove disputed B origin or target or A cue:
   same count and every gap within 2 ms inclusive for two wearer
   rows on opposite tags. Check 4,844 ticks, 337 waits, 301 starts,
   966 warnings, 552 exclusive, 549 direct origin links within 250 ms,
   448 within 20 ms, three clean. Reproduce both ±5 ms challenges.
   Stop and explain any discrepancy before interpreting changes.
3. Keep the same ticks, outcomes, local warnings and disputed-row set.
   For each pair, match positive trains of ≥3 clicks, equal length,
   each interval differing by <2 ms and starts aligned within 1.5 s.
   Use only reciprocal unique matches, irrespective of label. This
   estimates a mapping of arrivals, not an instrument clock. Show
   ambiguous matches, direction counts and ±3 s decoy link counts.
   For **each wait**, exclude links starting within 120 s of B's
   end on either recorder using the fixed offset. The window follows
   the bout gap in #297. Fit ordinary least squares of second onset
   against first on remaining links (at least five, nonzero time
   spread, positive slope). Use that line and its inverse. Report
   extrapolation and abstentions. Compare a constant median offset
   on the identical retained links. Alignment uses future records;
   this is a retrospective sensitivity check.
4. Report original, surviving, lost and new clean exclusive ticks,
   distinct waits, affected return windows and per-date counts.
   Track the identity of each warning by B origin, tick and A row.
   For the original three, give the shift, age and the observed
   offsets of the closest withheld matches before and after the
   tick, if any. Also check whether the same A row has a unique
   counterpart on B and whether it is the local cue. Repeat the
   linear fit restricting to links with neither label focal as a
   check on common-source selection. Give single-date omissions;
   a single date or no supported ticks leaves the biological
   question unresolved. Independently recount from the CSV.

Replay target: `python3 -I experiments/pause_alignment.py "$CSV"`.
Keep source data external. The claims concern recorded marks only;
no imputation of silence, individual identity or physical clock error.
