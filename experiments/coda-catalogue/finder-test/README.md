# The finder's two tests, record by record

The result is on [the page of the catalogue](../../../discoveries/coda-catalogue.md#how-a-coda-gets-in). `python3 recount.py` counts all shares and ranges of [first.txt](first.txt), [second.txt](second.txt) and [once.txt](once.txt) again from three tables. It needs only NumPy.

| File | One row is | Columns |
| --- | --- | --- |
| [pieces.csv](pieces.csv) | a stretch of 200 seconds of sound | `round`, `sea`, `kind` (near: a call of our earlier lists is in it, far: none within five minutes), `hunting` (1: far, but not recording 20110618_114230, where we had seen calls of three clicks in practice), `recorder`, `recording`, `from_s`, `seconds` |
| [trials.csv](trials.csv) | a hidden coda or a real call | `piece`, `what`, `clicks`, `level_db` (of a hidden one), `call` (of a real one: recorder, recording and start in seconds as in our [earlier Gulf](../../gulf-fast-start/calls.csv) and [Pacific](../../deep-callers/whole.csv) list, always the same for the same call), then the score by each method. Empty: this method did not find it |
| [finds.csv](finds.csv) | a find in hunting sound, so a false alarm | `piece`, `method`, `at_s` from the start of the piece by the program's clock, which is 1.3 of 100 off in the Gulf, where the sampling rate is another one, `score`. For each sea and method the highest 100 for each hour |

**Methods.** `first`: by the click alone. `ground`: with the echo from the ground. `both`: with the question about the voice, too, the one in use. `rows`: one more rule, only in the second round, left out.

**The count.** For each method the limit is set so that 5, 10, 20 or 40 finds an hour in hunting sound lie above it. A trial is a hit if its score lies above the limit. Hidden codas count from 22 dB, a hit needs every click right. A real call may be one click off. Each range draws whole recordings again, 6,000 times.

**Each real call once.** The places of the stretches were drawn by lot, one by one, and some overlap or are the same. So the 356 real trials of the first round are only 305 calls, and the 354 of the second 290. first.txt and second.txt are **weighted by trials**: a call in four stretches counts four times. In once.txt each call counts once in a round: if it is in k stretches, each counts 1/k. **Use once.txt for real calls.** At 10 finds an hour:

| Round | Calls | By the click | In use | Gain | Gain, weighted by trials |
| --- | ---: | ---: | ---: | --- | --- |
| first | 305 | 34.8 | 43.6 | +8.9 (2.6 to 14.9) | +5.6 (−3.4 to +13.7) |
| second | 290 | 27.6 | 33.4 | +5.9 (.0 to 11.9) | +6.8 (+.2 to +13.4) |
| first, Pacific | 103 | 23.3 | 27.2 | +3.9 (−8.7 to +17.2) | −2.2 (−18.7 to +18.6) |
| second, Pacific | 124 | 27.0 | 33.9 | +6.9 (−3.2 to +17.9) | +5.6 (−3.8 to +16.8) |

**The two rounds are not independent.** They share 82 recordings (of 143 and 135), and 58 pairs of their stretches overlap, 36 near known calls and 22 in hunting sound. 54 real calls are in both. Within the first round 42 pairs overlap, within the second 36. In hunting sound that makes 6.3 different hours of 6.6, and 6.4 of 6.7, so a false alarm there can count twice, too. The hidden codas are new in every stretch, but the sound around them can be the same.

**Where the records come from.** The first time we kept only the sums. For the review of 2 January 2027 we hid the same codas in the same sound again, with the same programs, the same locked weights and the same seeds. The first round gave every number again. In the second, two Gulf stretches came in that our first count had missed, 239 instead of 237. We can no longer tell why. second.txt is now the count with them. No share of hidden codas moved by more than .2 points, none of real calls by more than .6, and no reading changes. The [older count](https://github.com/Tenischev/whales2human/blob/54fc596a92/experiments/coda-catalogue/finder-test/second.txt) stays in the history.
