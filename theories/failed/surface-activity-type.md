# T-3281 · Does a coda type tell whether the caller is active or quiet near the surface?

**Not found, and this test could not have found the type it chose.** Off Dominica we asked whether the type of coda a tagged whale makes at 20 m or shallower goes with what its body is doing, active or quiet, and whether a type chosen on one social unit does the same in others. On Unit A the rule chose `10i`: none of its 15 scored codas came in the active third and all 15 in the quiet third. That is already a perfect split, and still 16% of the shifted activity records gave as large a difference (gate p = .157, limit .05). With so few codas even this perfect split could not pass, so the failure says little about `10i`. No rule was carried to the other units. They could not have scored `10i` either: of the seconds we count they hold five, all in the middle third, which the plan leaves out.

25 December 2026, corrected 26 December after an independent review ([what changed](#corrected-on-26-december-2026)) · @aklto with Claude Code (Claude Opus 5.5 chose the question and wrote the plan, both programs and the first page; Claude Opus 5.6 made the corrections) · [#3281](https://github.com/DenisSergeevitch/whales2human/pull/3281) · [Plan, committed before the score](../../experiments/arrive-leave/plan.md) (`b3940eb39`, dated coding note `4678988f3`, scorer `838f91d2f`) · [Output](../../experiments/arrive-leave/results/) · [Replay](../../experiments/arrive-leave/README.md) · Stage 6 Meaning, check *found*: **not passed**. Exploratory, on spent dates.

## The question, and who came close to it

A call that told a listener "I am active" or "I am resting", the same way in different units, would be a start of meaning beyond the dive. We found no merged study that sets the caller's coda type beside its activity near the surface. These come closest, all but the last two on the same tags:

- [T-1947](../current/way-down.md), [T-2742](../current/setting-dive.md) and [F04](dive-state.md) tie types to the phase of the dive. The surface was one class there.
- **[T-1897](gesture.md) (#1897) set the caller's own posture beside its coda type**, on 989 own codas of 16 wearers. Within a bout posture changed no more when the type changed (+2%, p .38). Over all codas the two go together, likely because of the dive. Here the measure is movement and not posture, and only at 20 m or shallower. *The plan missed this study.*
- **[T-1895](../current/exchange-state.md) (#1895) set the duration of `1+1+3` beside movement while the whale kept its depth**: with turning −0.21 (p .15), with jerk 0.00 (p .52). It looked at the tempo of one type, not at types.
- [T-1590](../current/surface-opening.md) (#1590, also @aklto) asked whether a fast opening in the top 10 m tells when the next dive starts. It could not be tested.
- [T-2090](pacific-day-social-context.md) (#2090) set the diversity of coda types beside socialising by survey day off the Galápagos. Not supported. [T-1655](day-talk.md) (#1655) did so with the length, rhythm and vowel of a day's codas. Not shown.

Open pull requests were searched in a list of 25 December 2026. None sets coda type beside the caller's activity near the surface. The nearest, [#3049](../current/dive-call-islands.md), has since been merged: on these tags the wearer was going down in 161 of 161 calls of one quick five-click shape, the calls that the shape was taken from. That is again the phase of the dive.

## What was done

- **Long stays.** The time between two foraging dives (deeper than 10 m and reaching 300 m), or between such a dive and an end of the record, or a whole record without one, if it lasts at least 30 min. **It is not all spent at the surface:** ATWOOD's stay reaches 174 m. Only seconds at 20 m or shallower are scored. Depth is smoothed over 5 s, from [S06](../../SOURCES.md#s06-depth-and-posture) through [tools/s06.py](../../tools/s06.md), repairs `faults,end`.
- **Activity.** VeDBA (length of acceleration minus its 2 s mean), averaged over the 60 s before each second. Per tag, the lower third of all eligible seconds is *quiet*, the upper third *active*. The middle third is left out.
- **Codas.** The wearer's own (`Focal` = 1) from [S19A](../../SOURCES.md#s19a-retagged-deployment), types as the table gives them, double credits by two tags removed (T-1947 rule).
- **Rule on Unit A only**, then the other units F, J, S, U. Null: the activity series of each stay turned round by 5 min to L − 5 min, 2,000 draws, the choice of type redone each time.

## Which codas count

Most codas are not scored. From the 1,423 own codas in the table ([output](../../experiments/arrive-leave/results/posthoc.txt)):

| Left out, with the reason | Codas |
| --- | ---: |
| Credited to two wearers | 102 |
| After the repaired end of the record | 25 |
| Inside a foraging dive | 508 |
| In a stay shorter than 30 min | 151 |
| In a long stay without one eligible second (115b) | 7 |
| **Left, in long stays** | **630** |
| At a second that is not eligible: deeper than 20 m (134) or in the first minute of the stay (5) | 139 |
| In the middle third of activity | 323 |
| **Scored** | **168** |

Unit A keeps 105 of 216 (49%), the test units 63 of 414 (15%). In the test units 308 codas fall in the middle third. We did not look into why.

## Result

| | Own codas, active / quiet | `1+1+3` | `10i` | Gate p |
| --- | ---: | ---: | ---: | ---: |
| **Unit A** (ATWOOD, one long stay) | 15 / 90 | 14 / 65 | **0 / 15** | **.157** |
| Units F, S, U (6 test tags with codas in these thirds; J none) | 26 / 37 | 26 / 26 | 0 / 0 | – |

T\* = `10i`, log odds ratio −1.85. The test statistic is undefined, since no test tag has a `10i` in the active or the quiet third. **Verdict by the plan: not found.** The other 11 test codas are quiet codas of FORK on 085a, of five other types.

| Variant | T\* | Gate p |
| --- | --- | ---: |
| Planned (own codas, terciles) | `10i` quiet | .157 |
| Independent recount, its own random stream | `10i` quiet | .147 |
| Halves at the median, no vote | `10i` quiet | .122 |
| Codas of all callers, no vote | `4R2` quiet | .062 |
| *Post hoc:* `1+1+3` forced | `1+1+3` active | .291 |
| *Post hoc:* all 4,194 allowed shifts in place of 2,000 draws | `10i` quiet | .154 |
| *Post hoc:* only eligible seconds shifted, the same 120 codas each time | `10i` quiet | .305 |

**Our guess was wrong both ways.** The plan guessed `1+1+3` commoner when quiet and `10i` when active. On Unit A `1+1+3` leaned to active (log odds ratio +1.33) and `10i` to quiet. Neither lean passed.

**With halves the test units do hold five `10i`, and they disagree:** 3 active and 0 quiet on 100b (Unit J), against the direction of Unit A, and 0 active and 2 quiet on 078a (Unit U), along it. Too few to say anything.

## Why this test could not decide

*All of this was computed after the score ([output](../../experiments/arrive-leave/results/posthoc.txt)). The program imports the scorer, so it is no second count. A reviewer's own program got the same stage counts, types by unit, null and eligible-only p.*

- **The gate was out of reach for `10i`.** With 15 active and 90 quiet codas, a type of 15 codas made only while quiet reaches a log odds ratio of 1.85 and no more. The 95th percentile of the null is 2.84. **How many would have done depends on how they are spread.** We renamed quiet `1+1+3` codas of ATWOOD as `10i` and computed the null anew each time, since it widens with the size of the type. With the extra codas in one run, as real codas come, 45 pass at 19 of 36 places and 50 at 28 of 31. Drawn singly at random, 32 pass in 17 of 20 draws.
- **The 15 codas are close to one event.** With a new bout after a gap of more than 5 min, 14 of them lie in one bout and 1 in another. All scored codas form 4 bouts in Unit A and 11 in the test units.
- **One whale chose the rule**, on one day: Unit A's scored codas are all ATWOOD's.
- **Few test codas are left to sort.** The test units' five `10i` (3 on 100b, 2 on 078a) are all in the middle third. For `1+1+3`, forced post hoc, the test is undefined too: on each test tag either all scored codas are `1+1+3`, or one of the two thirds is empty.
- **Units do share more types than `1+1+3` near the surface.** At 20 m or shallower `10i` occurs in Units A, J and U, `6i`, `6R`, `9R` and `10R` in A and U, `5R2` in F, S and U, and `9i` in F and U. Each is rare: 2 to 10 codas in any test unit.
- **Fewer encounters than tags.** Test tags 078a/078c and 119a/119b share days, and FORK wears 078a and 085a.

## Rivals, as measured

- **Depth.** Unit A: median 4.4 m quiet, 2.8 m active. Test units: 10.1 and 10.0 m. Depth bands could not be scored (test statistic undefined), so depth is not separated from type here.
- **Annotation and caller labels.** Codas in the top metre are often missing from the table ([T-1487](../current/deaf-surface.md)), and the caller labels follow loudness, so they can be wrong near the surface ([T-748](../current/caller-audio.md)). Both were named in the plan. Neither was measured.
- **Time in the stay.** Unit A: quiet codas 19 min after the stay began, active 45 min. Test units: 64 and 18 min.
- **Deep water inside the stays.** ATWOOD's stay holds 1,370 s below 20 m, 789 s of them below 100 m. The planned null moves these gaps over the codas. With the gaps taken out the p is .305, so the verdict stays. Three other stays end or begin in a deep dive that the record cuts off (091b, 106a, 133a, 504 to 594 m). None of their codas is scored.

## What this does not show

- **Not that types near the surface carry no information about activity.** Only a strong tie in a type with many codas could have been seen.
- **Not a test of socialising as observers define it.** Activity is from one accelerometer. No group size, contact or behaviour notes.
- **Reused tags.** All of them served earlier questions. The rule was chosen on Unit A only, but the plan's author knew the type tables of T-1947 by depth (not by activity).
- **Order of work, as git can show it.** The plan (`b3940eb39`), the dated coding note (`4678988f3`) and the scorer (`838f91d2f`) were committed within 90 seconds, and the scorer was written between the first two. The feasibility counts that led to long stays were run before the plan commit with `windows.py`, which the plan commit holds. Git cannot prove that no type was looked at beside activity before the plan. We state it, and the result files came only with `e0e3c6b05`. That commit also added the post hoc option `--type` to the scorer. The scorer as first committed prints the same planned output.

**Do not reuse the scorer as it is.** Rule 12 has a fault that did not matter here, because the gate failed first. If a type is never made in one of the two states on any test tag, the Mantel–Haenszel ratio is undefined and `score.py` would print FAILED for a perfect tie. Such draws are also dropped from the null, though they are its most extreme ones, which can make p too small. A later plan needs a continuity correction, or must rank such draws as the most extreme.

## Next test

On new tags, with three things fixed before the score. **Enough codas:** with the real types hidden, name as many codas as the type in question has, in runs, as a made-up type made only while quiet. Put it through the whole gate on the new tags' activity, with the null computed anew. Go on only if it passes. This uses the activity, but not which real type goes with it. **One depth:** compare active and quiet within one band, for example 0 to 4 m, because T-1895 found `1+1+3` faster at the surface than in whales hanging at 8 to 25 m in 5 of 5 encounters. **A count that chance does not reach:** the same sign on at least 7 of 8 tags (chance .035).

The fast and slow forms of `1+1+3` have the numbers, but T-1895 already set their duration beside turning and jerk in level whales and did not show a link. A repeat on the same tags would add nothing.

## Corrected on 26 December 2026

An independent review with its own program got the same table and the same verdict. It found these claims of the first version wrong or missing:

- *"Units do not share surface types other than `1+1+3`"*, and that group repertoire decides the outcome. **Wrong**, see above. The test units made five `10i`, in the discarded third.
- *"Outside Unit A only FORK uses several types in long stays"*, and PINCHY's eligible codas "are all `1+1+3`". **Wrong.** PINCHY has four types (64 of 70 are `1+1+3`), SALLY three, SOPH two.
- *"The types that sorted Unit A (`10i`, `4R2`) are ATWOOD's."* **Wrong for `4R2`.** 192 of the 195 on sw061b are other whales' codas. Of the wearers, SOURSOP (12) and FRUIT (10 while the tag was on) make most.
- *"`10i`, made only while quiet"*. It is 15 of ATWOOD's 19 in the stay. Two are in the middle third and two at seconds that are not eligible.
- *"A bout sits at one level of activity."* **Wrong**, found while checking the review. Two of the 4 bouts in Unit A and 2 of the 11 in the test units hold both active and quiet codas.
- *"15 codas in 2 bouts"* hid that 14 are in one.
- *Next test at 6 of 8 tags.* Chance reaches that in 14.5%.
- Not said before: that a perfect split could not pass, how many codas are left out, how deep the stays go, the fault in rule 12, the guess, T-1897, and T-1895's result on movement.
- **Counts in the plan**, which stays as committed: "30 arriving and 23 leaving own codas, on 3 tags" reruns as 32 on 5 tags and 23 on one of them, and "44 own codas in short breaks on 6 tags" as 44 on 5 tags. Neither changes the choice of design ([counts](../../experiments/arrive-leave/results/feasibility-windows.txt), [stays](../../experiments/arrive-leave/results/feasibility-stays.txt)).

**A second review on the same day** found a mistake in the corrections. They said that about 32 quiet-only codas would have passed. That held the null fixed, and it is too low for codas in runs. They also asked the next test to count enough codas without looking at activity, which cannot be done, because the threshold comes from the activity. And 7 of FRUIT's 17 `4R2` came after its tag was off.

One point of the first review did not hold: the .062 for all callers does not depend on dropping codas heard by two tags. None of the 694 dropped rows is on ATWOOD's tag, and the value is the same if one copy, or both, are kept.

## Credit

Calls and types: Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)). Depth and acceleration: Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen ([S06](../../SOURCES.md#s06-depth-and-posture)). Both rest on the field work of the Dominica Sperm Whale Project. The double-credit rule is from T-1947 (@boris-timofeenko, #1947). The S06 repairs are from #2428 (@Danikanik) and the people named there.
