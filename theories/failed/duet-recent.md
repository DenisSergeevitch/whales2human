# Can a recent click recording identify a returning whale?

**Recent recordings helped rank candidates. They also gave
convincing false names.** In New Zealand the closest recent
measurement belonged to the right whale on 17 of 20 returns,
compared with 9 using older measurements of the same candidates.
Then we tried 13 other whales whose names were missing from the
library. Six matched exactly one candidate. All six names were wrong.

[T-785](duet.md) · [#785](https://github.com/DenisSergeevitch/whales2human/pull/785)
· @Waland2 with OpenAI Codex · exploratory ·
[First plan](https://github.com/Waland2/whales2human/commit/d884c0009ad9c04881bfd9e8825fbbb41dfd8a8b)
· [Changes and prior exposure](../../experiments/duet-plan.md#short-returns-with-dated-alternatives--2026-12-21)
· [Replay](../../experiments/README.md#short-term-identification)

A sperm whale's echolocation click contains several pulses. Their
spacing, the interpulse interval (IPI), is related to body size.
Whales of similar size can look alike on this measurement. The
[previous analysis](duet.md#does-a-recent-reference-help) kept
8/8 short returns but lacked enough dated alternatives to check
false matches. Here we compare **different recordings** linked
by fluke photographs. We have no listener, received sound or
movement outcome in these data. The earlier [79 next-turn
forecasts](duet.md#did-another-whales-call-predict-b-taking-the-next-turn)
remain the behavioral test.

For social calls just days apart see the [30-day comparison](duet.md#what-held-over-days).
There, even the same two groups can keep their duration order
and both receive wrong names when more candidates are available.

## A known whale with a similar rival

In [Dickson's Kaikōura series, S785D](../../SOURCES.md#s785d-short-returns),
use every panel in Fig. 4.3. The six long histories yield 57
seasonal means from 162 plotted marks. Use only the 35 periods
from 2014 onward for the recent comparison, after the older
[Miller series](../../SOURCES.md#s785m-kaikōura-returns).
At the end of each period, hide the name and look back at most
one plotted year to its previous confirmed measurement. Six
openings, eight long gaps and one return with no rival leave
**20 comparisons on four whales**, .34–.97 years apart.

Take one reference from each other whale as close in date as
possible to the true **previous** visit, within half a year of
it and strictly before the query under every allowed alignment.
This first test uses the answer to construct comparable pairs.
For the second, build a library of each whale's latest confirmed
measurement in the year before the query. Use no query pulse to
select the candidates. Never update a reference from a guess.

Keep a name if the difference is at most **.20 ms**, as before.
Each return contributes one vote, including the fraction of its
other names rejected. The hard rival is closest in pulse spacing
to the *reference* before inspecting the query. Require 75% for
each of the first three scores overall and with equal whale
weights. Require 75% uniquely right to assign names. The last
column forces a choice without a cutoff.

| Comparison | True accepted | Other names rejected | Hard rival rejected | Only true accepted | Nearest right |
| --- | ---: | ---: | ---: | ---: | ---: |
| Matched dates, 62 alternatives | 20/20 | 79.3% | 8/20 | 8/20 | 17/20 |
| Same names, last pre-2014 values | 5/20 | 77.4% | 12/20 | 2/20 | 9/20 |
| Matched dates, equal whales | 100% | 78.1% | 36.7% | 36.7% | 79.2% |
| Prior year, 61 alternatives | 20/20 | 80.0% | 10/20 | 10/20 | 17/20 |
| Dominica, same field year | 33/36 | 72.5% | 10/36 | 9/36 | 27/36 |

**The closest rivals break the rule.** With a rival within .20 ms
of the reference, just 1/11 matched-date returns was unique, vs 7/9
without one. Removing the right name still left a match 12/20 times.
Even the best common cutoff in hindsight gives only 12 unique hits.
At .080 ms both true acceptance and hard rejection reach 15/20.
Allowing each mean to move favorably by .010 ms raises the upper
bound on unique hits to 15. At .20 ms hard rejection still reaches
at most 45%. Keep the original rule as a failure.

Splitting the same returns after inspection, both intervals kept
every true match. Within half a plotted year, hard rejection
and unique success were each 4/11 and the nearest name was right
9/11 times. Beyond half a year through one year the counts were
4/9, 4/9 and 8/9. The shortest plotted gap is .34 year.

| Returning whale | Matched visits | Unique | Nearest right |
| --- | ---: | ---: | ---: |
| LNL160 | 6 | 1 | 5 |
| HL160 | 6 | 3 | 6 |
| MTB170 | 5 | 4 | 5 |
| HL250 | 3 | 0 | 1 |

**All three nearest errors** occurred in both recent comparisons.
At HL250's third plotted period its previous value was 94 µs away.
HL140 was 10 µs away and LNL160 was 54 µs away. At HL250.4 the
gaps to self and LNL160 were 41 and 35 µs. At LNL160.13 they were
57 to self and 48 to HL250. The last two orders can reverse with
small reading errors. Allowing ±10 µs per mean guarantees at least
13 correct rankings and permits at most 19.

Choosing a random candidate averages 25.9% on matched dates.
Even the best of 720 fixed preferences for particular names gives
40%. The most recently measured name alone gets 2/20 in the
prior-year library. For the matched test, averaging acceptance and
overall rejection gives 89.7% vs 50% for a constant decision.
Dropping one whale from both sides gives 81.4–95.1%, dropping one
approximate half-year gives 88.0–91.5%. These are sensitivity
ranges. Among the 32 distinct reference periods, 17 also serve as
queries and one is used seven times. Ten half-year groups and
four returners cannot establish population accuracy.

## What happens when the name is missing?

Use all 35 Kaikōura periods. The prior-year library contains the
right name on 21, including one with no competitor. Of 14 without
it, two lists are empty. The others can include a known whale
after a long absence. Now add **different photo-IDs** as queries.
Of the other 31 whales in Table 4.1, 11 have inconsistent date
estimates and six have only earlier endpoints. Use the first
qualifying endpoint of each remaining whale, once. One finds an
empty library. Here and below a sole match must be within .20 ms.

| Queries | Nearest within cutoff, right / wrong / skip | Sole match, right / wrong / skip |
| --- | ---: | ---: |
| Name present, Kaikōura | 18 / 3 / 0 | 11 / 0 / 10 |
| Name unavailable, same histories | 0 / 4 / 10 | 0 / 2 / 12 |
| Other whales, nonempty lists | 0 / 9 / 4 | 0 / 6 / 7 |
| Name present, Dominica | 26 / 9 / 1 | 9 / 2 / 25 |
| Name unavailable, Dominica | 0 / 4 / 0 | 0 / 1 / 3 |

The sole-match rule rejected just **7/13** outsiders vs 75%
required. NN70 was 39 µs from MTB170 and 567 µs from the runner-up.
MTR280 was 3 µs from NN20 and 210 µs from the next candidate.
MLN90, MLN230 and MSS40 also matched MTB170 alone, and MTB150
matched HL160 alone. The other false nearest choices were
LNR240 → LNL160 and HB120 and MLN190 → NN20. Even without these
extra whales, HL250.2 and NN20.6 each matched HL160 alone.

Reverse the comparison. Add 26 recent endpoints from the 14 other
whales as possible references, still requiring the dates to qualify.
The 35 libraries now contain 184 entries altogether vs 108.
LNL160.15 switches to LNR100 and MTB170.3 to MLN90. Correct nearest
decisions fall from 18 to 16 and correct sole matches from 11 to 9.
These partial rosters omit unreported visits and other animals.

## A shorter comparison in Dominica

[Bøttcher et al., S785P](../../SOURCES.md#s785p-pulse-intervals-across-receivers)
plotted 50 individual recording medians from six repeat whales in
Fig. 4, with 4–368 clicks per recording. The [previous comparison](duet.md#what-changed-between-recorders)
used annual lines from the same study. Seven other recordings
lack plotted points. Exclude 2005 with just one name and ten
recordings. Hide one recording and compare it to each whale's
mean of remaining medians in that year. **Dates within year are
unknown.** Some recordings may share a day and references may
come later. This is a retrospective check with another population.

| Year | Returns | Nearest errors by whale.recording in plot order | Missing name → nearest |
| --- | ---: | --- | --- |
| 2008 | 12 | 4.4 → 7, 7.1–7.3 → 4, 9.1 and 9.3 → 3 | 3 → 9 |
| 2010 | 13 | 3.3 → 2, 4.4 → 7 | 6 → 7, 7 → 6 |
| 2015 | 11 | 6.2 → 4 | 4 → 6 |

In 2010 recording 4.4 was 166 µs from its own reference and
0 and 22 µs from whales 7 and 6. Recording 4.2 was closest to
itself at 249 µs and missed the cutoff. In 2008 recording 9.1
lost by only 1 µs. The two wrong sole matches with the true name
present were 2008's 7.1 and 2010's 3.3. Only 2008's singleton
got a sole match among the four missing names.

Give each year equal weight, then each returning ID within
year. True acceptance, overall rejection, hard rejection and
unique hits are 92.2%, 74.0%, 31.7% and 28.9%. Weighting the
ten whale-years equally gives 92.2%, 74.8%, 31.0% and 28.5%.
Dropping one year gives 26.7–30.8% unique and dropping one whale
gives 20.6–51.2%. With a close rival only 4/30 were unique, vs
5/6 otherwise. Across all cutoffs at most 15/36 can be unique,
at most 21/36 with favorable graph readings. Both miss 27.

Give each ID only **one** reference recording, hide all others
and average over all 72, 80 and 36 choices respectively. Nearest
ranking scores 64.9% with equal years then returners, vs 21.7%
uniform and 30.6% for the best fixed name order. Only 72/345,600
whole-name permutations within years did as well. These rearrange
an ID's queries together. The same individuals recur, size can
persist and coverage differs. This count describes the comparison,
without giving independent trials or evidence of recognition.

## Could a confidence rule abstain on the mistakes?

Adapt [@weals-theater's T-634](https://github.com/DenisSergeevitch/whales2human/pull/634)
to these photo-linked recordings. Give a rule the answers in
hindsight. It may take the nearest name or abstain. If it accepts
one case, it must also accept a closer or equally close first
choice with an equally distant or more distant runner-up. Use one
common rule per row. Skip ties and empty lists. A single name has
an infinitely distant runner-up. Count every wrong name as one
error. As a stress test repeat each known return with its true
name removed, keeping the original target count.

| Retrospective rule | Most correct with zero errors | Minimum errors to name half correctly | Minimum errors to name 75% correctly |
| --- | ---: | ---: | ---: |
| Kaikōura, original 35 | 15/21 | 0 | 1 |
| Add the actual outsider queries | 5/21 | 2 | 5 |
| Also add the masked returns | 4/21 | 3 | 10 |
| Dominica, original 40 | 5/36 | 3 | 9 |
| Also add the masked returns | 0/36 | 17 | 29 |

Two wrong choices suffice to block all 27 correct nearest names
in Dominica after masking. For 2008's 7.3 the closest two
remaining gaps were 6 and 490 µs, at least as favorable as 26
hits. For 2010's 3.3 they were 70 and 666 µs, covering nine hits
including the last one. These extra trials reuse the queries.

The exact counts depend on precision. Favoring every distance
by 20 µs permits up to 15/21 with actual outsiders and up to
16/36 in masked Dominica at zero errors. Wider photo allowances
in New Zealand change sole errors from 6/13 to 3/13 and the
zero-error limit with outsiders from 5 to 12. This weakens any
claim about *all* such rules. The fixed-rule mistakes remain.

## Could a human check two names?

Among returns with at least three candidates, take the two nearest
without a cutoff. The fixed comparison tries every order of names
and always takes the first two available. The last column uses one
measurement per reference and one for the query, enumerating all
choices.

| Known returns | True name in two | Random pair | Best fixed order | Single measurements |
| --- | ---: | ---: | ---: | ---: |
| Prior year, Kaikōura | 17/18 | 48.9% | 77.8% | 94.4% |
| Dominica | 35/36 | 43.1% | 63.9% | 91.2% |

Older New Zealand references give 12/18. With equal whale weights
the single-measurement result is 91.7% vs 80.0% for the best
order. With equal years then IDs in Dominica it is 90.8% vs
61.1%. **Across all queries**, including smaller lists and missing
names, the original lists include the truth on just 20/35 and
35/40. A shortlist cannot recover an absent name.

**The calendar can overturn the result.** With the enlarged list
and only demonstrably prior measurements the same 17/18 still
survive. Allow any rival that could fit the prior year and give
each the most confusing reading. At measured distances this
guarantees 16/18 in the original library and 13/18 in the larger
one. With adverse reading error the bounds are 15 and 11.

One [calendar consistent with the allowed photo windows](../../experiments/duet_recent.py)
actually gives **13/18**, below the 14 required. It uses the
same shift for all visits of each whale and always takes the
latest eligible measurement. In hindsight we chose shifts to
test the claim. The five misses below are possible together.
Their true dates remain unknown.

| Visit | Own gap in µs | Two closer names and gaps in µs |
| --- | ---: | --- |
| LNL160.15 | 129 | HL250 41, LNR100 59 |
| MTB170.4 | 142 | MLN230 19, NN70 103 |
| MTB170.5 | 80 | NN70 23, MLN230 61 |
| HL250.3 | 94 | HL140 10, LNL160 76 |
| HL250.4 | 41 | HL140 31, LNL160 35 |

## What the records leave unresolved

The Otago team photographed flukes and followed the diving
animal acoustically, stopping when another whale seemed closer
or louder. In Dominica the authors selected the start of strong
echolocation from lone adults, sometimes with a calf. Selection,
receiver angle, equipment and other whales can affect these
summaries. A photo verifies the animal observed. Exact emitters
and echoes cannot be rechecked from the graphs.

Two Otago histories disagree with Table 4.1 on count or span.
Dropping both leaves only two eligible returners. Requiring
all date estimates to agree as closely as for the extra IDs
also removes LNL160 from the original six. That leaves 14
comparisons on three returners, below the four-whale floor,
and seven sole errors on 13 outsiders. See the [extraction checks](../../experiments/README.md#short-term-identification).
The two populations have different methods, horizons and sampling.
The scores are exploratory and should stay separate.

A [separate turn test](unfamiliar.md#who-started-the-next-coda)
uses the pulse estimates from another tag and keeps the reference
list strictly earlier. All six correct pulse matches concerned
one pair on one date. We still need independent assignments of
returning and missing names on the same receiver.

**Next decisive test.** Freeze a roster before a new encounter,
using exact recording times, recent independent photographs and
positions on synchronized receivers. Include similar-sized
neighbors and genuine outsiders. Score the two-name list blind,
then use independent source labels to test whether a listener
changes its next action beyond its own recent behavior. These
results support checking candidate names by other means.
They cannot assign an individual to an unlocalized social call.
