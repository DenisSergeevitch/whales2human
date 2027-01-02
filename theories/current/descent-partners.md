# T-1930 · What is left to shuffle at 50 metres?

**Only two of seven groups could change the score** when a substitute companion had to match depth class and activity a minute earlier. Even a fourfold increase in the odds of a listed start could be detected at most **35.3%** of the time in this conditional experiment. Matching depth alone could give 37 false alarms in 42 equally likely assignments in one example.

@ormeilu with OpenAI Codex · [#4294](https://github.com/DenisSergeevitch/whales2human/pull/4294) · [Plan](../../experiments/descent-partners/plan.md) · [Exact counts](../../experiments/descent-partners/output.txt) · [Independent count](../../experiments/descent-partners/check.txt) · [Chance guide](chance-summary.md) · [Movement guide](listener-summary.md)

[Strangers](strangers.md) showed why a false partner should keep the common start of hunting. We tried to keep more of the schedule at the [86 descent decisions of #3380](../failed/descent-click-forecast.md). B crossed 50 m going down with no marks in the previous 130 seconds. Would its list show 11 marks within 30 seconds in the next three minutes? A was the deepest eligible other tag ten seconds before the crossing. An active minute had at least 20 A marks and an empty one had zero. The minute ended ten seconds before the crossing.

Keep B's clock, history and outcome fixed. Exchange A's recent flag among descents in the same date group with A on the same side of 50 m (>50 versus ≤50) and the same earlier flag (at least 20 marks in the preceding minute versus fewer). Each assignment preserving these totals gets one vote, including the original. Count starts after an active minute. The test asks whether that number reaches the top 5%, keeping ties together. All 45 active minutes occurred with A deep. Of the 41 empty minutes only 14 had A deep.

## Why two groups?

| Dominica group | Active | Empty, A deep | Empty, A shallow | Recent differs from earlier | Rows where the score can change, at most |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 4 | 0 | 3 | 1 | 0 |
| 24 Apr | 9 | 1 | 1 | 0 | 0 |
| 29 Apr | 7 | 5 | 6 | 0 | 0 |
| 2 Mar 2015 | 6 | 5 | 6 | 3 | 11 |
| 19 Mar | 8 | 0 | 1 | 0 | 0 |
| 31 Mar and 1 Apr | 9 | 2 | 9 | 1 | 10 |
| 10 Apr | 2 | 1 | 1 | 0 | 0 |

On 16 April the flags differ once, but there is no deep empty minute. On four other dates the earlier flag already tells the recent one exactly. Even on the remaining groups every disagreement could be shallow. The range is **0 to 21** rows in blocks containing both cue states and both outcomes. The largest group supplies up to 10 of those 21.

The [published counts](../../experiments/descent-click-forecast/output.txt) give starts by cue and depths by cue, separately. They do not say which empty minutes had both a deep companion and a subsequent start, or which flags changed. We enumerated every allocation allowed by those margins and the number of flag changes. There were 25,272 possibilities as listed and 22,308 after removing potential copies. These are possible tables, with no probabilities assigned. Other information such as the original fitted losses could rule some out. The two lists are bounded separately.

## How often does the test work?

Keep the same assignments in all three rows below. Under no recent link they are uniform within the full matches. To plant a link, multiply each assignment's weight by 2 or 4 for **each** start after an active minute, then normalize. This multiplies the odds of assigning the active cue to a success instead of a miss in a discordant swap. Only the rule for setting the cutoff changes between rows.

| What sets the cutoff | False alarm | Double odds | Fourfold odds |
| --- | ---: | ---: | ---: |
| Group, depth and earlier minute, either list | 0–5% | 0–15.7% | 0–34.8% |
| Group and depth, raw / copies removed | 0–88.1% / 0–100% | 0–95.9% / 0–100% | 0–98.9% / 0–100% |
| Group alone, raw / copies removed | 0 / 0–53.6% | 0 / 0–76.2% | 0 / 0–90.3% |

Ranges are exact extrema rounded to one decimal place, conditional on the specified null. They are neither field error estimates nor confidence intervals. The raw list has 23/45 starts after active and 23/41 after empty minutes. Removing matches leaves 23/45 and 15/41. For the observed 23, the fully matched upper tail ranges from 10/63 to 1 raw and 1/21 to 1 after removal. The latter can cross .05. Neither list guarantees a small tail.

**A counterexample.** On the raw list put all empty-minute successes in shallow rows except three on 2 March. Let those three deep successes be the three disagreements on that date and put all other disagreements in shallow rows. Then only one block can change the score. It holds six active minutes and three empty ones, all active earlier, with five starts. There are 84 ways to place six active flags among nine rows. Totals of 23, 24, 25 and 26 active successes across the study occur 10, 40, 30 and 4 times. A depth-only cutoff of 24 flags 74/84 of them under no recent link. The actual hidden allocation is unknown.

**Could another cutoff save it?** For a fixed table the likelihood ratio grows with the score. Take the highest scores first and draw lots at the boundary to use exactly 5% of the null mass. Even this best test reaches at most 432/1225 (35.27%) for fourfold odds, short of the planned 80%. One maximizing table has 12, 66, 102, 60 and 12 assignments at scores 21 through 25. Reject at 25 and on 1% of the ties at 24. Without the largest group the ceiling is 176/595 (29.6%). Without 2 March it is 1/10 and the ordinary test never rejects. The ceiling applies to tests controlling size within each fixed set of margins under this plant.

## Limits and replay

Exploratory audit of a scoring rule. The plant starts after selection and annotation. It does not measure sound detection, the power of the original ridge forecast or a whale's response. Exchangeability is assumed only in this constructed world. Matching the descent landmark, relative windows and group leaves exact hour, tag, speed, continuous depth, repeated wearers and prey unresolved. A shared sound may be listed twice. Removing matching runs may erase genuine starts. Neither list establishes direct arrival, identity, hearing or silence.

The input comes from [#3380](https://github.com/DenisSergeevitch/whales2human/pull/3380), using Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2 pressure and Marques et al. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists from the Dominica Sperm Whale Project and tag teams. No raw files reopened. [Clocks, screens, overlap and terms](../../experiments/descent-partners/plan.md#fixed-roster). Seek more separate groups with deep empty minutes **and** differing recent cues at the same earlier activity, verified source assignments and aligned continuous audio and pressure. Check coverage and power before opening outcomes.

From the repository root with Python 3.11+ standard library (tested on 3.15.3), both diffs should be empty.

```sh
python3 -I experiments/descent-partners/score.py | diff - experiments/descent-partners/output.txt
python3 -I experiments/descent-partners/check.py | diff - experiments/descent-partners/check.txt
```

Codex wrote both programs. The first uses binomial coefficients. The second explicitly places flags on rows, filters assignments by earlier activity and multiplies integer polynomials. Both reproduce the table counts, smallest observed tails and maximum ordinary rates, and the randomized fourfold ceiling, including both omissions. In the first output a witness lists deep empty successes then disagreements among deep active hits, active misses, empty hits and empty misses for each group in order, followed by (score, count) pairs. The witness maximizes randomized fourfold recovery for the full match and false alarms for the shortcuts. In the second output omission indices start at zero.
