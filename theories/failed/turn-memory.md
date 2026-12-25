# T-669 Continuing the previous turn pattern lost to always switching

**Retire the rule.** After a switch predict another switch, after a
repeat another repeat. On eight scorable dates that scored 59.33%
versus 64.35% for always switching, weighting dates equally. The rule
beat an exact rearrangement control (56.61%), but the gain fell short
of the planned five percentage points.

@TeaOwl with Codex · [Plan](../../experiments/turn-memory-plan.md)
· [Replay](../../experiments/README.md#t-669-turn-memory).
This exploratory test follows the strong alternation baseline in
[#663](https://github.com/DenisSergeevitch/whales2human/pull/663).
Use the nine other Dominica dates first. All dates have prior uses.
Unlike that paired test, this scores consecutive marks on one recorder.
The old four dates are a separate comparison, never training data.

## Which turns count?

Use [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) with
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) for
the date join. The [T-297 reader](../../experiments/pair_range.py)
could not date 133a by rounded time. Before scoring we checked its
52 rows by recording identifier instead. S19A assigns them to May 12,
2016, despite the [time change](recipient-pace.md). Keep S01 times.

Select the alphabetically first tag on each date. Stay within REC,
sort by start and split at overlaps (including touching), starts over
eight seconds apart, invalid calls or tied starts. Drop invalid and
tied rows. Of 2,058 rows, eight are invalid or tied. The scan breaks
538 times for overlap and 82 for long gaps. Exclude 447 short segments
(774 rows), 48 one-role segments (214) and 39 with more than two
roles (209). This leaves 853 calls in 174 segments.

At the end of the middle coda in each successive triple, predict the
first role for the third. The two-role filter and observed next mark
condition the analysis retrospectively. Missing marks cannot imply
silence. Roles are local annotation labels. An echo, third caller or
missed overlap could change the sequence. We make no wearer assignment,
claim about reception or inference of a behavioral response.

| Date | Tag | Segments with variable score / all | Correct / trials | Expected accuracy |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 2/5 | 16/26 | .6192 |
| 2014-04-24 | 114a | 0/0 | none | — |
| 2015-03-02 | 061b | 24/100 | 193/304 | .6049 |
| 2015-03-26 | 085a | 9/47 | 59/104 | .5516 |
| 2015-04-07 | 097a | 1/4 | 19/22 | .7898 |
| 2015-04-10 | 100a | 0/5 | 7/10 | .7000 |
| 2016-04-24 | 115b | 2/5 | 18/24 | .6479 |
| 2016-05-12 | 133a | 0/2 | 0/2 | .0000 |
| 2016-05-13 | 134a | 1/6 | 8/13 | .6154 |

After a switch the next transition switched 180/280 times. After
a repeat it repeated 140/225 times. Rows 2866–2868 give 1,2,1 and
a hit. Rows 3630–3632 give 1,1,2 and a miss. Both triples occur
in longer recordings. The 320/505 pooled hits give March 2 far more
weight than May 12. Always switching gets 265/505 pooled, so changing
the weighting reverses the comparison. Always repeating scores 35.65%
by date. Dropping May 12 alone changes 59.33% versus 64.35% to
67.81% versus 59.26%. That sensitivity limits any preference for
always switching. Omitting one date leaves a gain of 1.65 to 3.17 percentage
points over the conditional mean.

## Exact comparison

Preserve both endpoints and counts of each directed transition within
each segment. For two roles this fixes the alternating order of runs
and each role's number of calls and runs. Every ordered composition
of a role's calls into its positive run lengths is equally weighted.
Each run of length L contributes max(L−2,0) correct repeats. Each
internal singleton run contributes a correct switch. Count ways to
place singleton runs on edges and inside, then distribute calls beyond
two per longer run. Convolve the hit counts for both roles and across
segments. The self-test checks every binary string of lengths 3–9.

Only 39/174 segments on six dates allow any change in total hits.
The product reference gives a fraction .000544 reaching 320 hits.
This is conditional on independently rearranging segments and uses
their completed transition counts. It is neither a live forecast nor
a probability about independent whales.

## Why the pooled tail needs care

[After scoring](../../experiments/turn-memory-check.md) we counted
paths again, preserving transition totals separately for short and
long onset intervals. These controls use the future spacing. Each
tail includes ties. The last column omits March 2 from pooled hits.

| Control | Variable segments | Expected by date | Pooled tail | Equal-date tail | Omit March 2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 39 | .56610 | .00054 | .02401 | .03831 |
| Split at 2 s | 15 | .59102 | .02244 | .34012 | .77778 |
| Split at 4 s | 17 | .58164 | .00804 | .00343 | .08333 |
| Disjoint triples | 47 | .51425 | .00765 | .12320 | .07458 |

The two-second split nearly removes the excess. The four-second
split still gives a small equal-date tail. Neither establishes how
the local calling rhythm arose. Taking disjoint triples from the
start of each segment gives 142/245 hits and 54.43% by date versus
60.72% always switching.

With the last tag per date, accuracy is 67.43% versus 69.60% always
switching. Breaking segments above four seconds gives 82.83% versus
90.90%. Including one-role segments gives 75.05% versus 44.43%,
but their order is fixed and the conditional mean rises to 72.62%.
On the four #663 dates scored separately, 91/154 hits give 60.17%
by date versus 60.92% always switching and 59.37% expected.

For a new test use independently localized callers on continuous
recordings and predict the next role without selecting segments by
future role count. Compare with the recipient's recent pace and
movement before attributing a turn to a particular coda.
