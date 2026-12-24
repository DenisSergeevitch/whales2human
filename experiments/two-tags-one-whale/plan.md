# Plan · How far apart do two tags put the same dive on one whale?

22 December 2026, before the score. Claude Opus 5.6 for @yesetsissenov. A measuring check, not a claim about whales talking.

## Question

[T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) and [T-1428](https://github.com/DenisSergeevitch/whales2human/pull/1428) read lags of a few seconds between two tagged whales.
With two tags on **one** whale the true lag is zero. What do we read then?

**Nearest pages.** [Two tags](../../theories/failed/two-tags.md) compared buzz labels, and [T-554](../../theories/failed/two-depth.md) minute depths, on the same two whales. They found the records compatible to the minute.
[T-429](../../theories/failed/thirty-checks.md) measured the drift of the clicks. New here: the error in seconds, its causes, and what it does to published lags.

## Pairs

| Tags | How we know it is one whale | Both tags on | Departures to 200 m | Finest public depth |
| --- | --- | ---: | ---: | --- |
| sw19_248a/b | [Field report](../../SOURCES.md#s164f-double-deployments), Table 3.1 note 1. The same clicks for hours. Depths 5 m apart (rms) | 9.4 h | 9 | one a minute, and at each click |
| sw19_250a/b | Field report, same note | 19.1 h | 23 on both | one a minute, 24.8 s out of step |

**No other pair, and none from Dominica.** We laid the depths of 98 pairs of tags on one or adjacent dates in S429C, 14 in S06 and 16 overlapping pairs from the Gulf of California (Irvine et al., 2019) on each other.
Only 248a/b coincide. Other small gaps cover about half an hour, where one dive looks like another, or two tags at the surface. S19A names a different wearer for each of the two tags on all its paired dates.
The 12 Azores recordings of S340A do not overlap. S1230A has no public depth. S23 has no such pair. A tag with neither depth nor name in public could be missed.

## Events

- **Leaving the surface**, as in T-1384: last above 10 m before 200 m. With one depth a minute the moment is drawn back from the first two deeper samples. This is the main measure.
- **Coming up:** the same backwards. On 250 it can only see 4 s or more, so there it is not read.
- **Passing 300 m and 900 m** on 248, from the depths at its clicks.
- **Start of a buzz:** not measurable in seconds. Public labels are one a minute, and the click lists of 248a and 248b do not treat buzzes alike. [Two tags](../../theories/failed/two-tags.md) found no contradiction.
- **Start of a coda:** no list for these tags.
- **Bending down** (the pitch in T-1428): no public pitch for these tags. Where a tag sits hardly matters for pitch, so our error does not carry over to its 4.3 s. It does to its check without pitch, 4.0 s.

## Already seen

The first three departures of 248, in [development.txt](development.txt): the lag is −2.0 s (b first), alike in all three to .4 s. It is −5.4 s at 300 m. So the rest of 248 will hardly surprise us. **The open part is 250.**
For 250 we knew that one shift of 0 to 5 s lays one whole depth record on the other, and T-554's minute brackets. No lag at the surface was read. The Dominica counts below repeat published ones.

**One trap found.** The time stamps of 248b are .83 s off the clock of the shared clicks. We correct this. 250b has no click list, so an error of that size stays in 250.

The scoring mode was run once as a crash test with its output thrown away. Nobody has read a scored number.

## Score

For each pair the median of b minus a over its departures: 248 without the first three (6), all of 250. Shown raw, as T-1384 would read it, and with each tag's own zero at the surface.
A dive repeats the same constant, so **the pair of tags is the unit: two pairs**.

**What we can see in 80% of tries** ([power.py](power.py), sampled from single Dominica whales): about .35 s on 248, about 2 s on 250.

- **Limit** = the larger of the two medians plus twice the spread between dives of 248.
- A published lag is **above** the error if it is more than twice the limit, **below** if less than half of it, else **near**: such a lag cannot be told from two whales leaving at once.

| Published | Seconds | Expected if 250 resembles 248 |
| --- | ---: | --- |
| T-1428, second below 2 m after the first | 4.0 | near |
| T-1428, its limit for "at once" | 3 | near |
| T-1384, "within 10 s" | 10 | above |
| T-1384, "within 60 s" · T-1405, last minute | 60 | above |
| T-1442, two minutes · T-1229 (#1274), three minutes of silence | 120, 180 | above |

T-1442 estimates its departures to about 30 s, which is a larger error than ours. T-1182 compares two codas on one tag, so no clock enters and this error does not apply.

**Reading the outcome**

- 250 at 1 s or more with a 95% range that leaves out zero: a constant of seconds is seen on both whales. Lags near the limit need this caveat.
- 250 with a range inside ±1 s: the constant belongs to 248. One whale of two, and we say so.
- Anything else: 250 is too coarse to tell. The note then rests on one whale.
- "Tags do not matter for T-1428" if the limit is below 2 s.

## The published rules again

For the 12 Dominica departures within a minute of each other (T-1384's 10 m and T-1428's 2 m), add a constant for each pair of tags, uniform up to the larger median, and the spread between dives. 9,999 draws. Also with 3.65 s, which is 5 m between tags.
Print the range of the median and of the counts, and how often the error **alone** gives a median as large as the real one.
**A second reading is free of the constant:** the spread of the lags inside one pair of tags. A tag's place cannot make one pair leave .1 s apart once and 15 s apart another time. If that spread is more than four times the spread on one whale, the lags do vary between dives.

## Dominica

**The yardstick is for other tags on larger males.** For Dominica we can check parts of it only.

- **Clock.** Codas on both lists, some made by each wearer: the mean of the two delays is the clock, free of travel time. Possible on 119a/b (6 and 15 codas), 090a/b (61 and 13) and 091a/b (25 and 24). Not on 061 or 078.
  T-1182's 5 ms is a difference of two lags, from which the clock drops out. It shows short travel times and says nothing about the clock.
- **Place on the body.** A whale leaves the surface at 68 degrees and 1.2 m/s, so each metre between tags along the body gives .73 s at 10 m (101 single departures). Where the Dominica tags sat is not in the files.
- **Sensor against sound inside one tag.** T-429 found it good to .3 s on 18 tags, with 11 s missing on 091a.

## Strongest rival

The 2 s on 248 could be a slip between sound and sensor in one tag, not its place on the body. Both give the same sign down and up, and we cannot part them. Either way it is an error a lag between whales carries.

## Limits and refutation

Two whales, one season, one team, one tag type. Two pairs fix the spread between pairs only to a factor of .5 to 6.3. **One more pair** would make that .6 to 3.7, and a pair with depth ten times a second would replace our drawing back from minutes.
The note is wrong if a pair with fast pressure on one whale agrees within .5 s at 10 m on several dives.

Sources: S160W, S164F (Wensveen, Kvadsheim et al., 3S), S429C (Marques et al., no licence: counts, clocks and medians only), S06 (Jacobs et al., CC BY 4.0), S19A (Assayag et al.).
