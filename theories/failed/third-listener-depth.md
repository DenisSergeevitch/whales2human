# T-4229 · After a companion coda, the third tagged whale did not close extra depth

**Failed on three spent dates.** After a companion Focal coda, the leftover third tagged whale moved towards the caller's depth by **−12.4 m** more than in the 60 s before the coda (date-mean excess). Shifted coda times did as well or better in 849 of 999 draws (p = 0.85). The planned floor was met: 246 scored cues on 3 dates and 4 listener tags. The verdict is **failed**.

@a-sido with Cursor Grok 4.6 · 27 December 2026 · exploratory, reused dates · [#4229](https://github.com/DenisSergeevitch/whales2human/pull/4229) · [plan, committed before scoring](../../experiments/third-listener-depth/plan.md) (`9e4224ec28`, notes `84465514f9`, `8d2aa82877`, `04bfdc394b`) · [output](../../experiments/third-listener-depth/output.txt) · [recount](../../experiments/third-listener-depth/recount-output.txt) · [replay](../../experiments/third-listener-depth/README.md). Parents: [T-1667](../current/listener-map.md), [#4057](https://github.com/DenisSergeevitch/whales2human/pull/4057), [#4219](https://github.com/DenisSergeevitch/whales2human/pull/4219).

This moves no progress check. A failed listener test on spent dates leaves the bar where it is.

Sources: DSWP observations via Assayag et al. ([S19A](../../SOURCES.md#s19a-retagged-deployment)) and Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture)). Question guide: [movement and hunting](../current/listener-summary.md).

## Why this question

The frozen matched depth-gap rule of #4057 and #4219 needs two tags with Focal coda tables, continuous depth, and a joint depth state that repeats often enough for 8 quiet controls. Public files give no unused pair of that kind. The leftover third tags on 2, 19 and 31 March 2015 do give a different listener: a tagged whale those matched tests did not score.

This is not a cutoff change of #4057 or #4219. Those pairs stay closed. Three of the four listener tags here have no S19A coda table, so a quiet Focal control cannot be read. The comparison is the third whale's own previous 60 s, and circular shifts of the caller's coda times.

## What the tags held

| Step | Cues |
| --- | ---: |
| Wearer Focal codas that pass the coda rule, counted once per caller–listener direction (6 directions, 679 distinct codas) | 1,084 |
| Double-credited on another tag of the day | 16 |
| Mapped start and end on the listener clock | 627 |
| Both tags worn, records cover the window | 591 |
| Both whales ≥ 5 m | 339 |
| Depth gap ≥ 10 m, follow-up present | 246 |

The 1,084 counts 061b's 405 codas twice, once for 061a and once for 061c. With 061b counted once, the five caller tags hold 679 distinct codas.

The second program gives the same counts, date means, primary statistic, shift p and verdict. Moving every listener clock by its published bound leaves 247 scored cues one way and 252 the other. **Post hoc, 28 December 2026:** the primary statistic at those offsets is −6.2 m (−6.196375) at minus one bound and −15.3 m (−15.254253) at plus one bound. Both stay at or below 0, so the first failure clause still applies. The shift p was not recomputed at these offsets. The 061a and 090c clocks come from cameras, and [T-2858](../current/tag-names.md) notes that no sound confirms the 061a clock.

Two 061b Focal rows never enter: one 8-click coda has a zero interval, and one 54-click coda has `ICI40` = 0.

## Where the excess sits

| Date | Scored cues | Mean towards, m | Mean placebo, m | Mean excess, m |
| --- | ---: | ---: | ---: | ---: |
| 2015-03-02 | 208 | −2.2 | 3.1 | −5.4 |
| 2015-03-19 | 7 | 9.8 | 1.1 | 8.7 |
| 2015-03-31 | 31 | 25.1 | 65.4 | −40.4 |

On 31 March the third whale, 090c, moved towards the caller after the coda, but it had already moved farther towards that depth in the 60 s before. The coda did not add an approach.

On 2 March the two third listeners disagree. 061a has mean excess +8.9 m on 70 cues. 061c has mean excess −12.6 m on 138 cues. A shared response of the day would have moved both the same way.

19 March has only 7 scored cues on 078b. That date mean is positive, and it cannot carry the pooled result.

Leave out 31 March and the remaining date-mean excess is +1.7 m, still short of the planned 5 m. Leave out either other date and the excess stays negative.

## Counterexamples

Three 061c cues near listener second 15,024–15,043 have excess about −170 m and gaps of 24–35 m. They are one short stretch, not three independent dives. The largest positive excesses include a 061a cue at listener second 12,224 with a 427 m gap, and a 061c cue at 12,890 with a 715 m gap. Those large gaps do not reverse the date means.

## What this cannot show

That the third whale heard the coda. That Focal names the animal. That 061a, 061c or 090c was silent: S19A lists no coda rows for those tags. A word or a translation. A causal effect of the sound. Independence from earlier uses of these three dates. A confirmation or rescue of #4057 or #4219.

**Note, 27 December 2026, after a [pre-score review](https://github.com/DenisSergeevitch/whales2human/pull/4229#issuecomment-8130770277) that arrived after the score; corrected 28 December 2026.** The scored primary is −12.351068 m, so the verdict is failed by the first failure clause, primary ≤ 0. The overlapping +4 m example did not arise. A later plan should keep support and failure disjoint, for example by requiring the primary mean to reach +5 m before support.

- **Coverage and finite depth.** Coverage from t−90 to t+60 on both records is already plan step 4. Beyond the integer seconds of step 5, both programs also require finite listener depth at t−60 and t+60. That extra check removed no cues: 246 passed the depth-gap rule and 246 were scored. The recount also requires finite depth at every integer second from t−90 on both tags. Its count after step 4 is the same 591, so that removed none either.
- **Empty and per-direction shifts.** The [pre-score notes](../../experiments/third-listener-depth/plan.md#dated-notes-before-scoring) (`84465514f9`) already set both rules. A shift that scores no cue counts as not reaching the observed statistic; 0 such shifts occurred. Each caller–listener direction draws its own circular shift, so the two listeners of one 061b coda get separate shifts.
- **A date with no eligible cues in a shift.** The plan did not settle this. `primary_of` in [score.py](../../experiments/third-listener-depth/score.py) averages only the dates that still have at least one scored cue, so that shift's statistic is the mean of the one or two remaining date means. The recount does the same. The shift still enters the p-value, whose denominator stays 1,000. **Post hoc, 28 December 2026:** a replay of the same 999 shifts in `score.py` found 57 with one date missing, 56 without 19 March and 1 without 31 March. The other 942 kept all three dates. Of the 849 shifts that reached the observed statistic, 802 kept all three dates, which is 802 of those 942. The failed verdict does not depend on the shift p.

Both post-hoc checks come from [posthoc-shifts.py](../../experiments/third-listener-depth/posthoc-shifts.py), which reuses the unchanged scorer. [Output](../../experiments/third-listener-depth/posthoc-shifts-output.txt) and [command](../../experiments/third-listener-depth/README.md).

## Next test

A listener response still needs new synchronized pairs with an identified caller, a measured recipient, and enough repeated situations to compare against the recipient's own prior movement. Another cut of these three Dominica trio dates will not settle it.
