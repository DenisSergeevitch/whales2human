# T-3048 · Could FORK have taken the next turn?

25 December 2026 · @weals-theater with OpenAI Codex · [#3048](https://github.com/DenisSergeevitch/whales2human/pull/3048)
· [Replay and credit](../../experiments/third-phase/README.md)
· [Parent #3047](https://github.com/DenisSergeevitch/whales2human/pull/3047)

**Open.** On 19 March the earlier partner started next, yet FORK
started another coda only 0.4202 seconds later. On 26 March the new
number started twice more before FORK returned. In both cases FORK
kept clicking after the new number appeared. To test whether FORK
gave way we need to know what usually happens when its earlier
partner comes in at the same point in FORK's call.

**Neither conversation has that comparison.** On 19 March the
entry came after one FORK click. The only local repeat came after
five. On 26 March the entry came after three. The eight repeats
came after one, two, five (five times) or fifteen. We can discard
both time limits on matching and the counts still cannot agree.
[Event order and counts](../../experiments/third-phase/threshold.txt)

## What the records allow

The [parent comparison](https://github.com/weals-theater/whales2human/blob/c8db19a7b96acbc4eb0037af9d56e41ba27b4afa/theories/current/third-entry.md)
found the wearer started next within four seconds in 1/6 strict
third entries against 30/39 repeats. A fresh wearer start by four
seconds, even if someone else went first, occurred in 2/6 against
32/39. Both results could reflect how far the wearer had got in
its own series when the outside call began. An additional caller
could also take the next turn without delaying the wearer.

We reconstructed those six entries on four dates from Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment). A block is one tag,
recording and bout. Only the presumed wearer B and one outside number
A have started earlier in the block. Both started in the last seven
seconds, B most recently. The next outside start is a repeat by A or
the first appearance of a third number. These are retrospective local
labels. They establish neither the arrival of an animal nor who heard it.

Match on B's click count strictly before entry, elapsed time since
B began within 250 ms and time since its latest click within 100 ms.
This avoids selecting on whether B continued after the entry.
[Plan](../../experiments/third-phase/plan.md) · [Scores](../../experiments/third-phase/score.txt)
· [Independent reconstruction](../../experiments/third-phase/check.txt)

| Entries with at least one comparable repeat | Same block | Anywhere on that tag |
| --- | ---: | ---: |
| Ignore timing | 6/6 | 6/6 |
| Same click count only | 1/6 | 6/6 |
| Same count and elapsed time | 1/6 | 4/6 |
| All three requirements | **0/6** | **3/6** |

The remaining local candidate on 10 April needs at least 1.798
times the two tolerances scaled together. Doubling them saves that
one case only. Extending recent history to 30 seconds and allowing
either role to have started last gives **0/19** local comparisons
at the original tolerances. The planned comparison cannot estimate
a change. Even with perfect outcomes the six entries are distributed
3, 1, 1, 1 across dates. Two days with at least three were required.

## A comparison outside the conversation

Keep the same tag but cross blocks. This changes the question.
The matched three entries have 11 distinct repeats. Two lack
follow-up. A zero requires a later start in the block within the
next 30 seconds after the deadline. It describes the marks only.
A continuous recording of a silent whale cannot be inferred.

| March 2015 | Time to B after third, s | Times after matched repeats, s | B by four, third vs repeats | B next by four, third vs repeats |
| --- | ---: | --- | ---: | ---: |
| 2 · Atwood | 4.2428 | 1.4574, 3.1393, 4.0215, 4.0894, 9.3521 | 0/1 vs 2/5 | 0/1 vs 2/5 |
| 19 · FORK | 3.2095 | 4.0655 | 1/1 vs 0/1 | 0/1 vs 0/1 |
| 26 · FORK | 10.8030 | 3.9062, 4.0302, ≥12, two unknown | 0/1 vs 1/3 | 0/1 vs 1/3 |

For each entry subtract its mean across known repeats. Average by
day, then across days. One entry per day here. The parent used a
different weighting. Fixing the entries shows what changing only
the comparison can do. All figures below are percentage points.

| Same entries each time | Known repeats | B by four | B next by four |
| --- | ---: | ---: | ---: |
| Three, all eligible repeats on their tags | 197/203 | −28.27 | −59.94 |
| Three, matched by timing | 9/11 | +8.89 | −24.44 |
| Two FORK, all eligible repeats on their tags | 82/86 | −12.41 | −61.65 |
| Two FORK, matched by timing | 4/6 | +33.33 | −16.67 |

One example separates the two scores. On 19 March the earlier
number went first at 2.7893 s and FORK was back within four seconds.
Across all nine known matched repeats each of the three prompt
returns was also first. On 26 March the entrant started again at
3.5235 and 5.6032 s. One repeat had an even longer wait for B.

## How much does the four-second deadline matter?

The [planned alternative clock](../../experiments/third-phase/plan.md#other-clocks)
allows four seconds from B's last click if later than entry.
All 14 marked B codas continued, each with a click 150–400 ms after
entry. No new start fell between entry and the last B click.
The same nine repeats have known outcomes on both clocks.
On FORK both repeat starts just beyond four move inside, neither
third-entry result changes. The FORK difference goes from **+33.33
to −33.33 points**, the three-date difference from +8.89 to −15.56.
The last click is available only afterwards. Requiring overlap in
advance of the analysis would guarantee a subsequent click.

[After seeing the waits](../../experiments/third-phase/threshold-plan.md)
we moved the common deadline continuously from two to eight seconds
without changing any rows. On FORK the difference is zero before
3.2095 s, +50 points until 3.9062, +33.33 until 4.0302, +16.67
until **4.0655** and −33.33 thereafter through eight. Across three
days it turns negative at 4.0302. These boundaries reflect the
published timestamps. They have no demonstrated biological precision.
[All changes](../../experiments/third-phase/threshold.txt)

Capping the wait at 12 seconds gives a different view. FORK
returned 0.856 s sooner on 19 March and 4.158 s later on 26 March
than the matched means. Across all three dates the difference is
+1.044 s. Dropping a date puts the four-second difference anywhere
from −36.67 to +33.33 points. Assigning both missing outcomes
adversarially gives 0 to +13.33 points on all dates, +20 to +40
on FORK. These ranges address different uncertainties and neither
is a confidence interval.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [the joined codas of S19A cut
apart](../../experiments/s19a-rows/README.md) B returns within four
seconds after the third entry of 2 March. On the first clock the
three-date difference is then +42.22 points in place of +8.89, and
+13.33 to +80.00 when a date is dropped. Across all three dates B is
back 0.090 s sooner, not 1.044 s later. Assigning both missing outcomes
gives +33.33 to +46.67 points. On the clock from B's last click the
difference stays −15.56, so the two clocks now lie further apart. The
two FORK dates change in one place, −12.41 to −12.73. Listing every
click once, without the cut, changes none of this.

## Which FORK comparison survives?

* **19 March.** Both of the two pairs of clicks within 0.1 ms
  have identical within-click pulse intervals in the two rows.
  A 1 ms later cutoff for the prefix changes the count to two and
  loses the only repeat. Moving to the first unshared click
  130.496 ms later replaces it with another repeat. Both sides
  then return by four. Removing near-shared clicks or possible
  cross-tag duplicates removes this date. The tag was marked
  moved. The pre-entry median depths are 3.52 m versus 16.64 m.
  That fails the 10 m limit even with a one-second shift either way.
* **26 March.** No such shared click. The preceding counts of
  A and B are one and two in all six cases. Pre-entry depth
  13.61 m versus 16.33–20.01 m. All five repeats meet the depth
  and trend limits at all three alignments. Requiring two earlier
  starts by each role loses the entry. Its median pulse difference
  from B is exactly 0.10 ms, on the excluded edge of the strict
  [voice screen](../failed/voice-reply.md). The two earlier
  [fictitious entries](../../experiments/third-phase/score.txt)
  in this block both precede prompt returns, but neither includes
  a real outside start at that instant. Selecting earlier moments
  in a block known to continue can bias that benchmark.
* **31 March.** No qualifying strict entry. No behavioral inference.

[Depth check](../../experiments/third-phase/depth.txt) with Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) and [label check](../../experiments/third-phase/credit.txt)
with Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
and Beguš et al. [S58B](../../SOURCES.md#s58b-spectral-labels).
Both FORK triples are in the dialogue export. The spectral table
names only the wearer in each. These views reuse the same fieldwork.
No direct path or travel-time check identifies both outside sources.
Two calls could share a click through annotation or echo. The third
number could even represent a previously heard animal.

## Decision and next observation

The useful target is **a repeat at the same point in the same
exchange**. On new, independently localized exchanges first count
such opportunities blind to returns. Require verified coverage,
comparable depth and prior activity, and more than one encounter.
Report continuous waits alongside who starts next. A sustained
delay for B after new callers, surviving omission of each date and
wearer, would favor yielding. More intervening starts with stable
wearer waits would favor competition for the next turn. These data
cannot choose. See [joint starts](joining-summary.md), [pauses](pause-summary.md)
and [choice of comparison](chance-summary.md). No discovery or progress
check changes.
