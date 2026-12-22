# When do both tags support the credited caller?

[T-479 · #479](https://github.com/DenisSergeevitch/whales2human/pull/479)
· @weals-theater with OpenAI Codex · 2026-12-21 · retrospective

**Only one of three bouts passed.** [Pair distance](../current/pair-range.md#next-test)
asked whether the spacing of pulses inside clicks could check which
whale called. Even fitting the answers separately in each bout, the
two recorders together recovered at best **100%, 75% and 50%** of the
harder direction. The target was at least 80% of each direction in
every bout. Retire this particular rule.

The failure matters for the original motion question. Only two bouts
still supported a two-way fit after a separate pulse check. Both were
on 1 April 2015. The one apparent opening on 29 April 2014 lost an
entire direction. Its movement remains unknown.

[Plan before scoring](../../experiments/two-view-pulses-plan.md) ·
[Later checks](../../experiments/two-view-pulses-checks.md) ·
[Replay](../../experiments/README.md#two-view-pulses)

## What the upper bound allows

Let A be the alphabetically first tag and B the second. The credit
is the side with the only local role 1. Each tag gives a median
within-click inter-pulse interval (IPI) for a completed series.
Allow a different cut in milliseconds on each tag, with the same
side taking low values on both. Search both orientations and every
cut between distinct values, including constant decisions. A series
counts only if **both** tags predict its recorded credit. Missing,
split and wrong decisions earn no credit. Maximize the smaller of
the A and B hit fractions so a common label cannot carry the score.

| First S01 row on A | A hits | B hits | Joint ceiling | A alone | B alone | Ceiling after dropping any one link |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2645 | 11/11 | 4/4 | 100% | 100% | 100% | 100% |
| 2695 | 13/13 | 15/20 | 75% | 75% | 100% | 73.7–78.9% |
| 3413 | 1/2 | 14/14 | 50% | 100% | 50% | 0–100% |

All 64 links in these bouts have both medians. Allowing opposite
orderings on the tags leaves every joint ceiling unchanged. The
limit applies to two threshold decisions required to agree. A
different classifier could do better. This score uses the answers.

**Why the middle bout fails even with one omission.** On tag A,
four B credits (2724, 2726, 2728, 2734) have medians of 1.45–1.50 ms,
below every A credit. Their partners on B give 3.075–3.158 ms.
A fifth B credit, 2730, ties A credits at 2.900 ms. Only five A
credits lie below 2.900 ms. All other B credits lie above every
A credit. Assigning low
values to A and keeping at least 11 of 13 A credits sacrifices all
five. Reversing the order loses the high B cluster. Even dropping
one of those five leaves at most 15/19 B hits with enough A hits.

**Why the last bout is fragile.** On A the only two A credits (3413
and 3416) have identical medians of 3.317 ms. On B their matches
(3508 and 3511) give 2.342 and 5.233 ms, straddling every B credit.
No single cut on B can keep both and any B hits. S01 line numbers
include the header. We did not adjust the apparent half intervals.

## Withhold each linked call from both views

In the same bout, take the median for each credit on each tag from
all other complete links. Require the centers to differ by more
than 0.10 ms on both tags with the same ordering. Keep a link only
when both tags uniquely favor the recorded credit by nearest center.
These labels come from neighbors. Agreement cannot verify identity.

Refit the [original model](../../experiments/pair_range.py) on
supported links with at least five total and two per side. Here q
is the fitted extra sound path at the mean time of the respective
fit. The change is its fitted trend over the included span. Neither
quantity is the actual distance between animals.

| First row | Supported A / B | Abstentions | Original q → filtered q | Original change → filtered change |
| --- | ---: | ---: | ---: | ---: |
| 2645 | 11 / 4 | 0 | 0.372 → 0.372 m | −0.139 → −0.139 m |
| 2695 | 12 / 14 | 7 | 1.889 → 1.062 m | +2.984 → +0.486 m |
| 3413 | 0 / 14 | 2 | 2.737 → unavailable | +4.944 → unavailable |

Eight decisions split and one failed the ordering check.
None of the 55 retained links proves a physical source. Repeating
with the clean first three IPI fields gives ceilings of 75%, 65% and
50% (100%, 86.7% and 100% among 14, 27 and 15 complete links).
It retains 13, 23 and 14 links. The middle fitted change becomes
−0.947 m, still inside the 3 m floor. The last fit remains impossible.

## Controls and limits

Rotate each complete credit sequence, including positions missing a
pulse reading, against its own fixed measurements. Refit all cuts at
each shift. Average bouts within day then days equally. On 1 April
the two bouts give 87.5% and 1 of 495 arrangements ties or exceeds
it. On 29 April the figure is 50% with 13 of 16. These are also the
two leave-one-date results. Together the mean is 68.75% with 294 of
7,920 arrangements at least as high (8 ties). For the early screen
it is 60% with 657 of 7,920. The rotation preserves circular runs,
not changes in geometry or ordinary activity. It cannot override
the failure of the 80% requirement.

## Which calls drive the change? Post hoc

Training on the earlier April 2015 bout and applying the same
nearest-center check to the later one retained 26 links. The reverse
check retained 15 of 15. Both bouts share a pair and a day.

Removing one A and six B links from the middle bout reduced the
estimated path change by 2.498 m. Only **16 of 503,880** subsets
dropping those counts gave a change as low or lower. Every one
omitted the same last five B credits, the five difficult rows
above. Dropping circularly consecutive blocks within each direction
gave 2 of 260. These counts hold for both the original and subset
spans. Each comparison includes one tie.

The whole bout still spans 134.4093 s, but the B span falls from
133.4457 to 103.1818 s. Individual omissions on the original fit
give +2.718 to +3.199 m. After filtering, dropping one more link
gives −0.823 to +0.697 m. The calculation uses the difference of
the separate delay slopes times 750 m/s and the span in seconds. It measures sensitivity
to losing the end of one series. These are not random deletions.

## A narrower lead for future checks, also post hoc

Without looking at the roles, flag consecutive links if **both**
medians move more than 0.10 ms in the same direction. Compare
the flags to changes of the credited side. Here a repeat means
the credit stayed on the same side.

| First row | Flags among switches | Flags among repeats |
| --- | ---: | ---: |
| 2645 | 3/4 | 0/10 |
| 2695 | 8/23 | 0/9 |
| 3413 | 2/3 | 0/12 |
| Other 15 bouts | 2/2 | 1/58 |

The first three bouts give 13/30 versus 0/31. Keeping disjoint
neighbors from the first link gives 5/14 versus 0/17. Starting
from the second gives 8/16 versus 0/14. The two passes reuse
observations. There are 13 additional unmeasurable repeats outside
those three bouts. The counterexample is 2100/2386 → 2111/2397.
Both readings rose while the credit stayed on A. [T-71](../current/voice-marker.md)
already questions the first credit using the same type of evidence.
Keep the miss. Future work could freeze this flag on independently
localized calls and inspect the waveform around the five late rows
before fitting motion. The flag misses many switches and names no whale.

## Coverage and credit

Reuse [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
from the Dominica Sperm Whale Project. Rebuild the T-297 links
by their full click gaps, tag clock window and competing-mark checks
before accessing IPI. Of 368 candidates, 33 were outside the
window, 51 had two credits, 111 neither and 21 competing marks.
Count each of the remaining 152 links once. Keep the original 18
bouts with at most 120 s between links. Only three had two-way fits.

Of 304 views, 292 join uniquely on recording, exact onset, count
and all gaps. Nine lack a row, two disagree on count and one on gaps.
Use [T-176](../current/alternating-voices.md) medians of at least
three finite positive IPIs excluding 65535. The early check requires
the first three in [1,7] ms with range at most 0.30 ms. There are
140 and 123 complete links respectively, or 138 and 121 excluding
the T-71 warnings 2100 and 2152. Neither touches a two-way bout.

The 2014 bout is on a development date. The 2015 bouts use a spent
date as a retrospective audit. The nine 2016 links lack a complete
pair of medians. A separate implementation using integer click
times and a separate least-squares fit reproduced the links,
ceilings, rotations, fit changes and omission counts. All checks
reuse the same records. [Receiver effects](../../discoveries/pulse-views.md),
similar voices and shared annotation can all affect this result.
