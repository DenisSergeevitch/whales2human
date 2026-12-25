# T-628 · A nearby click did not pull pulse spacing closer on average

**The predicted shift failed.** Within 68 non-wearer codas the mark
near a wearer click was on average **0.896 ms farther** from the
wearer's pulse reference than the isolated mark, weighting ten dates
equally. Yet more close marks fell within .10 ms of that reference
(36 versus 28). A few large errors can outweigh many small matches.

A different pattern warrants a check on raw sound. In **17 of 70**
cases the recorded pulse interval nearly equalled the gap to the
competing click itself. The original plan included that count. The
position and timing controls below followed the result. They suggest
possible measurement interference, without identifying its cause.

[PR #628](https://github.com/DenisSergeevitch/whales2human/pull/628) ·
[Frozen plan](https://github.com/weals-theater/whales2human/commit/70513d2f404444e0e22d734a1e7330473cbabd89)
· [Replay](../../experiments/README.md#competing-clicks-and-pulse-spacing)
· @weals-theater with OpenAI Codex · exploratory

## Stereo follow-up

[The waveform audit](../../experiments/crossing-audio.md) covered
one of the 17 table matches and 12 controls. On that match the
marked 3.050 ms separation gave peaks 3.125 and 3.2417 ms apart
on two channels. Only one met tolerance. Neither method identified
an unambiguous pulse interval. A post hoc waveform change near
the later arrival was also present on seven of eight comparable
controls. The cause of the table match remains unresolved.

## What the comparison measures

A click contains pulses. Its recorded inter-pulse interval (IPI)
can resemble that of the wearer, even when a coda is assigned to
another source. In [#552](https://github.com/DenisSergeevitch/whales2human/pull/552#pullrequestreview-6438825768)
the preceding coda often overlapped the wearer too. Here we hold
the receiver and the annotated coda fixed and change **which click
we examine**. We cannot determine which whale was heard or whether
it responded. [#602](https://github.com/DenisSergeevitch/whales2human/pull/602)
tested receiver differences and long pulse estimates. We borrow
its separation bands. [#615](https://github.com/DenisSergeevitch/whales2human/pull/615)
tested audio recovery on May worksheets. We use published table
fields only.

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and assign each tag its modal date via the coda identifier in
[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues).
Of 3933 rows, 157 lack a role. There are 1423 wearer and 2353
non-wearer rows on 22 tags. Reconstruct marks by adding positive
intervals to the start, stopping at a gap or 40 clicks. Build a
reference on 18 tags with at least ten complete wearer codas at
least 30 ms from every recorded non-wearer click. Take the median
of their coda medians using at least two valid readings per coda.
This uses the whole recording. The comparison is retrospective.

Drop 12 incomplete non-wearer codas and 71 more without a reference.
Veto 149 with any wearer click within 2 ms inclusive. Of the rest,
2047 lacked a mark in (2,10] ms of a wearer click and four lacked a
mark at least 30 ms from every wearer click. Select the smallest
separation, then the nearest isolated mark by time, breaking ties
by earlier click number. Both positions are chosen before reading
their IPIs. All 70 close marks and 68 isolated marks had valid
readings. Do not substitute another mark.

## The frozen test

Score the isolated mark's absolute IPI distance to the reference
minus the close mark's distance. A positive value supports the
prediction. The comparison fixes the coda but cannot hold angle
of arrival, click position, reflection paths or assignment errors
fixed. All times are on one receiver per comparison.

| Modal date | Measured pairs | Positive | Mean score, ms |
|---|---:|---:|---:|
| 2014-04-16 | 8 | 3 | −.986 |
| 2014-04-24 | 1 | 1 | .008 |
| 2015-03-02 | 19 | 9 | −.506 |
| 2015-03-19 | 2 | 1 | .008 |
| 2015-03-26 | 17 | 12 | −.858 |
| 2015-03-31 | 3 | 3 | .117 |
| 2015-04-01 | 7 | 2 | −1.917 |
| 2015-04-10 | 5 | 2 | −.837 |
| 2016-05-12 | 5 | 4 | .467 |
| 2016-05-13 | 1 | 0 | −4.456 |

The pooled mean was −.756 ms, the median +.008 ms, with 37 positive,
30 negative and one tie on 13 tags. Omitting a date gave −1.047 to
−.500 ms. Under independent symmetric date effects, 1005/1024 whole-date
sign assignments met or exceeded the observed mean. A date can have
multiple views and the same animal can recur. The mean was negative
whether the isolated mark came first (31 pairs, −.576 ms) or later
(37, −.907 ms).

- S19A line 2617 (header as 1), mark three reads 8.325 ms at a
  separation of 8.4113 ms. Mark two reads 3.075 ms against the
  wearer's 2.917 ms. Score −5.250 ms.
- On line 189 mark three reads 3.108 ms, mark four 1.325 ms and
  the reference 3.092 ms. Score +1.750 ms.

For the .10 ms wearer band, 19 pairs were inside at both marks,
17 only at the close mark, nine only at the isolated mark and 23
at neither. Assigning the two missing readings either way gives
seven to nine extra close hits out of 70. Moving all wearer marks
50 ms earlier or later and reselecting gave +.309 ms (137 measured)
and +.082 ms (153) on 12 dates apiece. These shifts change which
codas qualify. They are timing controls, not a correction.

## Could a separation between clicks enter a within-click field?

[Additional checks recorded after seeing 17/70](../../experiments/marker-crossing-checks.md)
compare both IPIs with the **same** close mark's gap to the wearer,
using .10 ms tolerance. On the 68 complete pairs, five match at
both marks, 12 only at the close mark and one only at the isolated
mark. The 17 close matches span six dates, seven on 26 March 2015.
The two shifted selections give 3/137 and 5/155 measured close hits.

Rotate the gap values within each tag in source-row order while
holding the selected IPIs fixed. The average was 9.04 matches.
Including the real alignment, 13/10000 had at least 17. Three tags
supply only one pair and one of these contributes a fixed match.
This check breaks associations with position and context too.

Across the 3776 assigned rows, 21198 of 21365 reconstructed positions
have usable IPIs. Another 108 valid fields follow the recovered
prefix. Of these, 37 exceed the declared click count, including 20
on complete rows. None of the 70 selected codas has such a trailing
field. The public table cannot independently verify each physical
pulse. Assuming IPI j refers to mark j, compare the same separation
with adjacent positions. The preceding field matches in 3/53, the
selected field in 17/70 and the following one in 4/63. On 46 complete
interior triples the counts are 2, 11 and 1.

The equal-date score is −1.821 ms on the 17 gap matches. The other
51 still give −.359 ms, ranging from −.462 to −.241 after deleting
one date. This is a split on a measured outcome. Neither the split
nor the rotations establish that a detector captured the wrong pulse.

Codex designed and ran the audit. A second calculation from exact
integer clock ticks reproduced all 364 timing selections including
shifts, their positions, references, available IPIs and date means.
The decisive next check is blinded remeasurement on synchronized
raw recordings of the same click where only one receiver has the
competing arrival. Preserve the original waveform and compare
against ordinary isolated-click errors before assigning a source.
