# At least 64 starting clicks underlie 72 Blake silence scores

2 January 2027 · [#5891](https://github.com/DenisSergeevitch/whales2human/pull/5891)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/f8842f73cc1b920153cd6843ba3b536ed691a093)
· [Code](../../experiments/gap-credit/analysis.py) · [Counts and lines](../../experiments/gap-credit/result.txt)

The guaranteed count fell one short of 65, our threshold for saying
at least 90% must be distinct. **The same recorded detection could
account for at most eight extra credits under these checks.** How
many actually repeat cannot be inferred from the printed times and
directions. Even 72 different detections might come from far fewer
animals.

[#3198](coda-answer.md) counts one hunting direction at one coda.
The authors say the same whale can appear several times. We asked a
narrower measurement question. Can the very same click mark the
beginning of a long gap for more than one coda?

## Two limits on reuse

A direction must have been active shortly before the coda. The
starting click can precede the first coda click by at most twice
the earlier pace, and can follow its last click by at most four
seconds. For a gap with a measured end, the next click must also
fit inside the search window. The same start must lie within
3° of each listener direction. We widened the time and angle
limits for rounding. In different recordings the table entries are
different by construction, even if two sensors heard one animal.

| Necessary checks within file | Candidate pairs | Rows with no partner | Guaranteed distinct starts |
|---|---:|---:|---:|
| Time | 18 | 43 | 57 |
| Direction | 25 | 41 | 55 |
| Both | 9 | 55 | 64 |

Of 402 coda cases, 72 had a long gap in 35 files. Fifteen had
no next detection within the search. We allowed different measured
lengths even at one start because two gates can admit different
subsequent clicks. To get a lower bound we searched for the
smallest partition in which any two rows assigned the same start
pass both checks. A second enumeration found 64 rows no two of
which can share a start. The two bounds agree on the partition
problem. A compatible pair still needs a real click in the overlap.

On 3 October 2019 lines 841 and 842 in the
[listener table](../../experiments/coda-answer/scored/score-listeners.csv)
could share a click at 434.284–436.068 seconds. Lines 842 and 843
could share one at 440.056–440.376. The two intervals are disjoint,
so only one extra credit is possible here. Four of the eight
possible extra credits come from 16 April 2019. Omit that date
and the guarantee rises to 46 of 50. Omitting any one file-start
date gives 88.06% to 92.00%.

**An extra check after the score.** Seven pairs within a file have
exactly equal finite lengths to the printed millisecond. All seven
passed both tests and could be paired without reusing a row. For
example, lines 104 and 105 give 4.917 s at two codas 1.757 s apart.
This makes them useful places to look for the actual click indices.
No equality of lengths entered the bound.

## Where the gap begins

One finite gap must start before the coda ends. On line 429 the
17.873 s gap and the search cutoff force the left endpoint to
precede the last coda click by at least .871 s after rounding
allowances. No finite gap was forced before the first coda click.
That leaves open how often a pause was already underway.

Run `python3 -I experiments/gap-credit/analysis.py` with Python 3.12.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Same [#3198 scores](../../experiments/coda-answer/scored/README.md)
and recordings, including uncertain species and directions.
No adjustment to the published silence rate or shifted comparison.
Future scoring should keep detector indices for both ends and a
second receiver to distinguish a gap in detection from a pause.
