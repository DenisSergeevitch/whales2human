# T-3107 · Do double clicks precede a pursuit?

**Open.** A new feeding buzz began in 22 of 40 eligible windows on
the same tag. Raising the forecast probability after a double-click
mark reduced average Brier error from **.2894 to .2634**. But just
three encounter groups supplied three or more cases each, against
five required. In those three groups alone, the update raised error.
Only five windows let us ask about a second tag.

2 January 2027 · @weals-theater with OpenAI Codex ·
[#5802](https://github.com/DenisSergeevitch/whales2human/pull/5802)
· [Plan](../../experiments/double-before/plan.md)
· [First commit](https://github.com/weals-theater/whales2human/commit/0e51f8ce8e5172f1048f15681d8bcc7b9b554280)
· [Listener guide](listener-summary.md) · Exploratory, reused recordings.

## From proximity to a forward test

[@rskvazh's T-3107](../../discoveries/double-clicks-as-blackfish.md)
found 186 double, triple and other short sequences marked `dc` in
the Norwegian 2019 records filed under DW. About 92% lay within 60 s
of a buzz, counting either order. We used the original times and
labels. No padded blackfish flags entered this calculation.

Require five full seconds of regular clicking before the mark. Wait
two seconds, excluding buzzes already present in the ten seconds
before the mark or during the wait. Predict a **listed buzz start**
within the next 30 s. Compare with up to ten earlier searches of the
same age on the same tag, ranked by time since the preceding buzz,
buzz count and search time in the past five minutes. An earlier
opportunity has to be at least five minutes back. A control outcome can enter
the earliest part of the current five-minute history. These are search intervals,
without individual click or source verification.

Use earlier hits plus one divided by opportunities plus two as the
probability p. Increase this by .15 times the remaining chance
1−p. Lower squared probability error is better.

| Group | Hits / cases | Mean p | Ordinary error | Increased risk |
| --- | ---: | ---: | ---: | ---: |
| 241 | 1/2 | .250 | .313 | .269 |
| 243 | 2/5 | .300 | .197 | .194 |
| 244/245 | 2/8 | .542 | .271 | .313 |
| 248 | 1/2 | .417 | .118 | .128 |
| 250 | 0/1 | .417 | .174 | .254 |
| 253/254 | 2/2 | .267 | .542 | .392 |
| 255 | 13/19 | .535 | .257 | .235 |
| 259 | 1/1 | .333 | .444 | .321 |
| **Equal groups** | **22/40** | **.383** | **.289** | **.263** |

[Output and examples](../../experiments/double-before/results.txt).
The equal-group hit rate was .542. Decreasing p by 15% scored
.306. Five groups favoured increasing risk, including 259 with a
single opportunity. A mark on 243a had one hit in ten controls and
no subsequent start in the real window. One on 254a had one in eight
and a real start.

## Why only 40 of 186?

One mark lacked five minutes of history. 114 lacked a continuous
five seconds of prior regular clicking. Sixteen were already in or
near a buzz in the excluded interval, 14 had a recent dc, and one
had fewer than five controls. None of the remaining cases lacked
later coverage. A late mark establishes list span only.

The [check after scoring](../../experiments/double-before/limits.txt)
also reproduced the earlier **185/186** within ±5 s of a regular train.
Only 72 had five full preceding seconds. Another 94 fell on a train
that had not yet lasted five seconds, including three exactly at its
start. Ten had a recent train but fell outside, nine had only a
later train nearby and one had neither.

- The 395 matched control times were distinct but came from 336
  earlier search runs, one used six times. Their outcome windows
  form 329 sets after joining overlaps. Keep entire encounters
  together. Four control windows overlapped the start of the current
  history. Increasing separation to 332 seconds to rule this out
  after scoring gave .28949 to .26357, still 40 cases.
  Leaving one group out gave savings from .008 to .036.
  Omitting 243, whose S429C click list had a recording alias,
  gave .303 to .273. This test uses the S2648R annotation table.
- Excluding cases whose dc note mentions a buzz changed no eligible
  case. Ignoring the first five seconds after issue on both sides
  left 18 starts and a change from .313 to .278.
- After scoring, giving each case equal weight gave .265 to .252.
  Keeping only groups that contributed at least three cases each
  gave **.242 to .248** on 32 cases. A one-second prior search
  requirement yielded 57 cases with seven such groups, but only
  four improved. A ten-second requirement left 34 cases and three
  groups with enough support. None of those checks replaces the plan.

## Could it predict the other tag?

Of 116 marks on tags with a designated companion, 86 failed the
sender history, 24 failed the recipient history and one had too
few controls. Of the remaining five windows, a buzz on the other
tag followed in three. The increased forecast scored .256 against
.300, each of the three groups weighted equally. Delaying the
outcome window five seconds made no difference. Moving the sender's
clock five seconds earlier gave two hits, five seconds later three.
Only [241](../failed/norway-pair-separation.md) has strong field
evidence of sustained proximity. Its single case had no start.

These are marks on tags. Echoes, another animal's clicks, sonar
exposure, a common feeding layer or annotation around a forthcoming
buzz could make one event appear to precede another. No individual
assignment, reception or evidence of absence. The existing coding
correction stands. No progress change.

**Next test.** On new synchronized encounters, assign double clicks
from audio with the following buzzes hidden. Retain the five-second
search condition and require at least five groups with three cases
each. A failure to beat ordinary risk overall and in five groups
would retire this update. Require independently checked arrivals for
a test on the companion.

## Replay

Python 3.10 or later, standard library, no manual choices.

```sh
python3 -I experiments/double-before/count.py
python3 -I experiments/double-before/check.py
python3 -I experiments/double-before/limits.py
```

Codex wrote both implementations. A [separate sweep](../../experiments/double-before/check.txt)
agrees on the digest covering all 40 primary cases, outcomes and
ordered control times and on the errors to six places. No human recount.
[Two checked inputs](../../experiments/double-before/plan.md#inputs)
from [@rskvazh's extracts](../../experiments/dc-blackfish-audit/extract/README.md).
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Burslem,
Miller and Isojunno, [OSF v1](https://doi.org/10.17605/osf.io/g698z)
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), 3S field
and acoustic audit teams.
