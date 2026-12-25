# T-586 · Can two beats give away a missing click?

**Picking the gap closer to two beats identified the edited sequence
54.65% of the time with equal weight per date.** We had asked for 60%.
We would retire this screening rule. How often real clicks go missing
is still unknown.

## Two almost identical openings

On 26 May 2007 two Pacific calls give this comparison. We hid click
four in one row. At the fourth visible click, which row did we edit?

| S02 CSV line | Gap 1, ms | Gap 2, ms | Visible gap 3, ms | Difference from two beats |
| --- | ---: | ---: | ---: | ---: |
| 21542 | 26 | 31 | 63 | 6 / 57 = 10.53% |
| 21574 | 26 | 30 | 63 | 7 / 56 = 12.50% |

The rule picks line 21542. In fact **line 21574** had two gaps of
31 and 32 ms that we joined. Both rows continue. Their next gaps are
223 and 71 ms, which the rule never sees. We chose this example after
scoring. It has the smallest maximum difference across the first three
visible gaps (1 ms). The only other pair this close, lines 20695 and
20713, ties exactly under the rule.

## The comparison we set up

A pause lasting two beats can arise when a mark disappears. A whale
could also produce that spacing. Before treating a gap as a change of
rhythm, can we tell a simulated omission from an unchanged annotation?

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/4dcb5825c5f7760cec6e31a0505af7de1101cd80/experiments/hidden-fourth-plan.md)
· [Code](../../experiments/hidden_fourth.py) · [Replay](../../experiments/README.md#hidden-fourth-click)

Use the intervals up to the fourth **visible** click. Each original
gap must be at least 15 ms. The first two must be within a factor of
1.2. Define a beat as their mean. Keep a visible third gap of
1.75–2.25 beats, either unchanged or made by hiding the fourth click
and adding the third and fourth gaps.

For each unchanged row use every edited row from the same date,
location and listed clan (unknown matches unknown). Match the two
opening gaps individually within a factor of 1.15. Never pair a row
with itself or an identical complete interval sequence. These checks
removed zero comparisons. No matching by eventual length or coda
type. Give one point if the edited gap is proportionally closer to
two beats, half for a tie and zero otherwise. Average over matches
for each unchanged row, then over rows per date, then over dates.
Random guessing between two possibilities scores 50%.

## Pacific results

Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy
Weilgart and colleagues' [S02 archive](../../SOURCES.md#s02-pacific-codas)
has 24,237 rows. As in [#84](syntax.md), 36 year-only dates and one
year conflict prevent reliable date matching. That leaves 24,200 rows
on 255 dates. No repeated catalogue keys. Of 350 unchanged openings
on 95 dates, 133 lacked a match. Of 7,900 possible edited openings
on 200 dates, 1,444 supplied matches. A single edited row could
appear up to 28 times.

| Test | Matched unchanged rows | Dates | Right / tied / wrong pairs | Date mean |
| --- | ---: | ---: | ---: | ---: |
| Main | 217 | 49 | 2,021 / 10 / 2,000 | 54.65% |
| Both joined gaps within 25% of the beat | 216 | 49 | 2,019 / 10 / 1,987 | 54.91% |
| A visible fifth click on both sides | 30 | 21 | 66 / 0 / 42 | 52.99% |
| Drop repeated sequences on the same date, post hoc | 215 | 49 | 2,013 / 10 / 1,974 | 54.68% |

The plan required 30 matched rows on at least ten dates, a date
mean of at least 60% and above 50% after any one date omission.
Coverage and omissions passed (53.70–55.79%). **The mean failed.**
On 27 dates the rule beat chance, on four it tied and on 18 it lost.
The largest date, 18 April 1987, scored 36.46% over 31 unchanged
rows. Twenty-four dates each contributed only one unchanged row.

After scoring, we checked weighting and uncertainty. Weighting rows
equally gives 51.73%, weighting all 4,031 pairs equally gives 50.26%.
The latter gives repeated comparisons disproportionate weight.
Resampling 49 dates with replacement 10,000 times gives a descriptive
95% interval of 45.36–63.69% (seed 586, sorted draws 250 and 9,750).
It includes chance and our screening target. Dates may share groups
or animals. Pair counts cannot serve as independent trials.

The continuation check uses later information. It drops 226 unchanged
and 3,326 edited candidates without a marked fifth visible click before
matching. The duplicate check drops *every* copy of repeated full gap
lists for a date, two unchanged and 20 edited candidates. Rounded
intervals can coincide.

Gašper Beguš's separate [S03 sample](../../SOURCES.md#s03-galapagos-codas)
has 687 rows on 23 dates. Comparing within date alone, the same opening
calipers gave **zero matches** between 16 unchanged and 20 edited
candidates. No transfer score. Only dates and intervals were used.

## What this tells us

This is an exploratory reuse of two catalogues. We fit nothing and
kept the scoring rules fixed. [#84](syntax.md) forecast the next gap
after smaller deviations. [W01](../../discoveries/closing.md) forecasts
a marked ending from click nine onward. We test neither prediction here.

We know which row we changed. We cannot tell whether the untouched
recording already missed clicks, whether either row includes echoes
or overlapping calls, or whether any whale heard this sequence.
The edit always needs a fifth original click. Real losses might depend
on level, timing and direction. A decisive follow-up needs synchronized
channels with independently identified arrivals. Test which marks one
channel misses while another resolves two direct clicks from one source.

@weals-theater with OpenAI Codex · [#586](https://github.com/DenisSergeevitch/whales2human/pull/586)
· [Boundaries](../current/endings.md). Codex designed and ran the test.
A separate local implementation using pandas joins and decimal
cross-products agreed on all 8,155 planned pair decisions, including
ties and continuation checks. It also confirmed zero S03 matches.
This checks arithmetic on the same recordings.
