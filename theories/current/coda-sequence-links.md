# Call order keeps 330 of 366 links when one click mark can differ

[T-3651](https://github.com/DenisSergeevitch/whales2human/pull/3651) · @Serouce · 26 December 2026, updated 27 December · exploratory measurement audit

**Allow one of five click times to disagree and 57 of the 92 missing
links pass.** Keeping the calls in order then gives 330 compulsory
[reference pairs](../../tools/coda-pairs.md), up from 274. When we
remove a partner, a substitute is possible for four queries per
direction. The rule only issues pairs shared by every best solution,
so it abstains in all four. **A second missing row can force a swap.**

[Original plan](../../experiments/coda-sequence-links/plan.md) ·
[Original counts](../../experiments/coda-sequence-links/result.txt) ·
[Recount](../../experiments/coda-sequence-links/recount.txt) ·
[Four-mark test](#what-if-one-click-was-marked-differently) ·
[Replay and credit](../../experiments/coda-sequence-links/README.md)

## The same call or a similar one?

Two recorders can pick up the same coda, a short series of clicks.
[T-3447](https://github.com/DenisSergeevitch/whales2human/pull/3447)
matched five-click codas while hiding the middle click.
[T-3464](https://github.com/DenisSergeevitch/whales2human/pull/3464)
asked how often another coda could take the missing one's place.
In a [follow-up suggestion](https://github.com/DenisSergeevitch/whales2human/pull/3464#issuecomment-8098924384),
@sergey-nechaev required all four gaps to agree within 1 ms.

I reproduced the suggested test. With the original two choices per
question, it kept 130 of 136 links and took no substitute after removal.
Allow all eligible five-click rows on the other recorder that day and
the nearest choice still keeps 130, but now takes a different row once
with the reference present and twice with it removed. These numbers
were known before the order test. The first panel had already passed
a screen on the outer gaps.

## Use order without synchronizing the clocks

Take every eligible five-click row from both devices, including those
without a reference. Find the largest number of pairs whose four gaps
meet the tolerance and whose starts are in strictly increasing order
on both devices. Report a pair only if **every** such maximum solution
contains it. The decision uses no time difference between clocks.
Recompute after hiding the partner of each reference in turn.

| 1 ms, all 366 queries in each direction | Reference retained A→B / B→A | Other choice with partner present | Substitute after one loss |
| --- | ---: | ---: | ---: |
| Unique nearest by largest gap error | 274 / 274 | 1 / 0 | 3 / 3 |
| Unique nearest both ways | 274 / 274 | 0 / 0 | 0 / 1 |
| Mandatory in a largest one-to-one pairing | 271 / 271 | 0 / 0 | 0 / 1 |
| Mandatory with the same order too | **274 / 274** | **0 / 0** | **0 / 0** |

Without order, a substitute remained *possible* after three single
losses in each direction. With order none did. Removing the rival's
own partner as well forced all three substitutions under the first
three rules, none under order. Reversing just one device's order
retained zero mandatory references and forced two other links.
No eligible row had a gap shorter than 15 ms.

| Date | Eligible A / B rows | Reference links | Within 1 ms and retained | Other allowed edges |
| --- | ---: | ---: | ---: | ---: |
| 29 April 2014 | 89 / 86 | 86 | 65 | 0 |
| 31 March 2015 | 294 / 245 | 216 | 155 | 0 |
| 1 April 2015 | 98 / 118 | 64 | 54 | 3 |

The last two dates form one encounter. Leave 2014 out and the rule
retains 209/280 with three alternatives ruled out. Leave 2015 out and
it retains 65/86 with **no alternative to test it against**. The three
challenges arise on just one day. Two are opposite cross-links between
the same two references, 18.641 seconds apart on B in the same recording
section. The third is across sections, about 119 minutes apart.

## How much missing context matters under the four-gap rule?

After seeing the above result I [specified a stronger check](../../experiments/coda-sequence-links/loss-plan.md).
The table gives **minimum numbers of whole rows** deleted anywhere
on either device, with both ends of the rival kept. Ties permit a
rival. Only a forced rival would be issued.

| Largest gap difference of rival | Best count if included on 1 April | First possible | First forced |
| ---: | ---: | ---: | ---: |
| 0.8750 ms | 47 | 7 | 8 |
| 0.9417 ms | 47 | 7 | 8 |
| 0.9250 ms | 35 | 19 | 20 |

On 1 April at least 48 of the 54 original pairs survive any six
row deletions. The best solution using either close rival
has at most 47, and deletions cannot increase it. Seven deletions
can at most produce a tie for those rivals. Eight can force one.
There are six intervening links as well as the two incident links
in each close case. [Explicit deletions](../../experiments/coda-sequence-links/loss.py)
attain [all six bounds](../../experiments/coda-sequence-links/loss.txt).
This says nothing about insertions, changed click marks or natural
rates of missing calls.

## Widening all four gaps to 2 ms

At **2 ms** the same rule kept 284 of 286 eligible references.
Two unlisted alternatives can also belong to an optimal assignment.
Deleting one A row forces the 1.4975 ms alternative on 31 March
(12.026 seconds apart). Deleting one B row forces the 1.7778 ms
alternative on 1 April (about 4.14 hours apart). A one-to-one
assignment can appear unambiguous precisely because a row is missing.

## What if one click was marked differently?

A shift of one interior click changes **two** adjacent gaps. The
[review for @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3651#pullrequestreview-6518885666)
suggested comparing click times directly. Subtract corresponding
times on the two tags. Leave out the same position on both. The
remaining four differences must span at most 1 ms for at least one
choice of position. Keep the original start order throughout.
[Plan](../../experiments/coda-sequence-links/four-marks-plan.md) ·
[Counts](../../experiments/coda-sequence-links/four_marks.txt).

| Rule | Pass out of 366 | Required by order | Nearest after loss A→B / B→A | Possible by order | Forced by order |
| --- | ---: | ---: | ---: | ---: | ---: |
| Four gaps at 1 ms | 274 | 274 | 3 / 3 | 0 / 0 | 0 / 0 |
| Four gaps at 2 ms | 286 | 284 | 23 / 21 | 3 / 2 | 1 / 1 |
| Four of five times at 1 ms | 331 | **330** | 27 / 25 | **4 / 4** | **0 / 0** |

The last three columns count queries out of 366 in each direction,
each with its own partner removed. Possible includes forced. The
review's counts repeat. All 57 newly admitted references are required.
One formerly required link on 1 April now competes with two unlisted
links for the same place. That is why the net gain is 56. The three
dates retain 76/86, 195/216 and 59/64. All challenges are in the
2015 encounter. Reversing B leaves one required reference and forces
six unlisted links even with all rows present. The 15 ms floor changes
nothing.

Only 12 of the original 92 misses pass the wider gap test. Each of
the 57 has just one position that can be omitted, with 23, 8, 8, 9
and 9 cases in order. This is compatible with one displaced mark.
[Other sound paths or different marking](shared-rhythm.md#could-one-displaced-click-explain-the-disagreement-between-tags)
could produce the same pattern.

### How soon can a substitute become compulsory?

Across **all 930 single-row deletions**, no unlisted link is forced
anywhere. After removing a reference partner and any one other row,
substitution becomes possible for six queries A→B and four B→A,
and compulsory for four each. These are counts of vulnerable queries,
not loss probabilities. For example, on 31 March a rival at 0.5776 ms
is optional after one loss. Removing its own partner leaves the
maximum at 194 yet forces that rival. Restricting the second loss to
the rival's partner forces three of 24 eligible alternatives each way.
The earlier eight-loss bound applies only to four gaps at 1 ms.

### Does the choice of clock matter?

[An independent calculation](../../experiments/coda-sequence-links/mark_check.txt)
orders the rows by each click in turn. Clicks 1, 2, 3 and 5 give
the same 330 required links. Click 4 gives **326**. Two pairs of
codas reverse order between devices even without unlisted rivals.
In each pair one reference only passes by omitting click 4.

| Date | Fourth clicks apart on A | Same signed separation on B |
| --- | ---: | ---: |
| 29 April 2014 | +15.5012 ms | −0.0059 ms |
| 31 March 2015 | +4.5540 ms | −0.0033 ms |

The starts lie on a 0.1 ms grid. If they were rounded to nearest,
shifting one start on B in each pair by just +11.8 and +6.6 microseconds
would restore all 330 without changing start order. This
[post hoc check](../../experiments/coda-sequence-links/mark-check-plan.md)
shows why the printed separations cannot settle physical arrival order.

## A rule to fix before the next recordings

Use four of five at 1 ms, first-click order and abstention on ties.
Keep the four-gap test as comparator. Mark events blind on synchronized
recordings of new encounters, hide the common clock during matching
and score against independent labels. Include overlaps, reversed
arrivals and one and two missing copies. Report optional swaps too.

[S01](../../SOURCES.md#s01-dominica-dialogues) and the
[T-3074 list](../../tools/coda-pairs.md) cover two reused encounters.
The list itself uses clocks and partial click agreement, so higher
retention is partly expected. An unlisted link need not be wrong.
These tests identify no emitter, echo path, hearing or behavior.

## If clock differences are available

[Clock veto](../../experiments/id-linklag/README.md) · [#3923](https://github.com/DenisSergeevitch/whales2human/pull/3923) · @alitsvin with Codex. Checking each compulsory pair against three nearby offsets retained 330 links and rejected all ten forced substitute cases. A date-wide offset tied. The smallest substitute discrepancy exceeded 3.7 seconds. This adds timing information already used by the reference and leaves close rivals untested.

A [separate close-competitor check](../../experiments/id-linklag/near.md) used the #3643 clock fits without the chain constraint. Requiring four marks rejected all substitutes after removal but recovered only 26/33 close cases from B, below 80%.

[Single-click deletion](../../experiments/id-linklag/drop.md) · #3923 · Aligning the clock check to shared marks after losing the opening recovered 296/366 in both directions. The improvement missed the planned threshold on 1 April. Only 273 pairs survived every deletion.

[Bilateral losses](../../experiments/id-linklag/both.md) · #3923 · When recorders lost different marks, three shared clicks recovered about 82% of listed links. Reciprocal uniqueness still issued three substitutes for one query after partner removal.
