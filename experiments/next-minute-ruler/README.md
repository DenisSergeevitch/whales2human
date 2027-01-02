# T-5735 · Could a listener that copies a tenth of its neighbour's real change have gone unseen? In four of five next-minute tests no, in one yes

2 January 2027 · @lenin2001 with Claude Code (Claude Opus 5.6) · [#5735](https://github.com/DenisSergeevitch/whales2human/pull/5735) · [plan, public before the score](plan.md) · [score](score.txt) · [looks without a vote](after.txt) · [looks chosen later](later.txt) · [second program](check.txt) · [shared encounters drawn together, after the review](shared.txt) · an audit of recordings used before, **no claim about whales**

**Planned verdict: STANDS.** Five open requests by @kviz781 ask if what one hunting whale changed in a minute helps to forecast what another changes in the next. None shows such an advantage. Three of them add that even a whale that copies a tenth of its neighbour would have been found. We thought that sentence too strong, because the made-up whale had copied the errors of the measurement too. **We were wrong about most of the series: the sentence was right, although its trial was too kind.** It holds for click pace, bearing, loudness and number of clicks. **For the height over the horizon ([#5699](https://github.com/DenisSergeevitch/whales2human/pull/5699)) it falls:** there a whale that copies 12 to 14% of the real change could have hidden, and 13 to 15% once [shared encounters are drawn together](#shared-encounters-drawn-together). All these limits rest on [what we assume of the ruler](#what-the-limits-rest-on).

**This holds for an answer that comes a whole minute late.** Of an answer after ten seconds these tests see about a seventh.

## What was asked

A recorder on the sea floor follows two whales. Whale A clicks faster, or turns. Does whale B do the same a minute later? To show that the test would notice, three requests add a tenth of A's **measured** change to B and find it. But a whale can only follow what its neighbour really does, and a measured change holds the errors of two minutes. [T-5544](../../theories/current/true-gap.md) by @rashevskiivv had shown that this can hide a follower in another test.

How large the errors are, a second recorder tells. In the autumn of 2019 two of them lay 281 m apart off Florida. On 12 days 289 tracks of the one match a track of the other. These are **pairs of tracks, not 289 whales**: the matching begins anew with each pair of recordings, and one whale can be in many. (The plan says whales. That was wrong.) We take what both hear as real and what one hears as error.

## What came out

| Change from one minute to the next | Request | Slope on the measured change | Real part of a measured change | **B could copy at most** (two ways) | A tenth |
| --- | --- | ---: | ---: | ---: | --- |
| Click pace | [#5687](https://github.com/DenisSergeevitch/whales2human/pull/5687) | +0.006 (-0.012 to +0.022) | 76% (64 to 91) | 3.0%, 2.7% | excluded |
| Bearing | [#5691](https://github.com/DenisSergeevitch/whales2human/pull/5691) | +0.026 (+0.009 to +0.047) | 58% (42 to 69) | 8.7%, 7.4% | excluded, by a thin margin |
| **Height over the horizon** | [#5699](https://github.com/DenisSergeevitch/whales2human/pull/5699) | +0.019 (-0.002 to +0.043) | **40% (27 to 53)** | **12.0%, 14.1%** | **not excluded** |
| Loudness | [#5697](https://github.com/DenisSergeevitch/whales2human/pull/5697) | +0.015 (+0.001 to +0.035) | 45% (38 to 52) | 7.8%, 5.9% | excluded |
| Number of clicks | [#5695](https://github.com/DenisSergeevitch/whales2human/pull/5695) | +0.009 (-0.003 to +0.020) | 31% (18 to 49) | 7.7%, 2.7% | excluded |

*Ranges are 95%, whole recorder-days drawn. The slope says how much of A's last measured change B adds in the next minute, beside B's own last change. "At most" is the upper end of slope over real part: first with the same real part at all places, then with the same error. Our program finds the cases of all five requests to the last one, 16,531 to 19,569. This is the planned count, as it was scored.*

- **On the measured change a tenth is excluded in all five.** These are the limits for the slope that @DenisSergeevitch had asked for in review. Only the requests on height, loudness and number had claimed a tenth. Of these three sentences the one on height should go, or say "of the measured change".
- **No request changes its verdict.** All five said `NOT_SUPPORTED`, and nothing here supports a follower.
- **We expected the bearing to fall too. It did not.** Its slope and that of the loudness even lie a little above zero. That is no sign of an answer: A's change *after* B's, which B cannot have known, has about the same slope (+0.032 and +0.012). The last change less this later one leaves -1.0% of the real change for the bearing (-4.2 to +2.1) and +0.8% for the loudness (-2.4 to +4.4). Perhaps the two share a course or the sea around them. We did not test why.

## Shared encounters drawn together

*Added after the review by @DenisSergeevitch. No number above was changed.*

The planned count drew the recorder-days of the cases by lot, and apart from them the 12 days of the ruler. But the two recorders of the ruler are also in the cases, on nine dates both of them, often with the same encounter: for the bearing 227 pairs of A and B are in twice, as the automatic review found and we confirm. And ten of the 12 days of the ruler are dates of cases too, with 28% of the cases of the bearing. So we draw again: one place on one date is one block, whichever recorder heard it (336 in place of 345 for the bearing), and a date gets **the same weight in the cases and in the ruler**.

| Change from one minute to the next | As planned | **Drawn together** | Twelve days of the ruler in each draw | Word, all three |
| --- | ---: | ---: | ---: | --- |
| Click pace | 3.0%, 2.7% | 2.9%, 2.6% | 2.9%, 2.6% | stands |
| Bearing | 8.7%, 7.4% | 9.0%, 7.0% | 9.0%, 7.1% | stands |
| **Height over the horizon** | 12.0%, 14.1% | **12.8%, 15.1%** | 12.3%, 14.3% | **falls** |
| Loudness | 7.8%, 5.9% | 8.0%, 5.8% | 8.0%, 5.8% | stands |
| Number of clicks | 7.7%, 2.7% | 7.7%, 2.7% | 7.4%, 2.7% | stands |

- **All five words stay, and with them the verdict.** We also repeated every planned look that rests on a draw, 17 for each test ([output](shared.txt)). Of these 85 words two change, both at the edge. For the loudness with BLE2019-705 alone as the table "cannot tell" becomes "stands" (9.9 and 9.1%). For A's *next* change of bearing, which nobody can answer, "falls" becomes "cannot tell" (11.4 and 9.3%). The last change less the next one still shows no sign of an answer in any test, and the numbers on quick answers below move by 2 points at most.
- **Why the limits move.** [Step by step](steps.txt), over eight seeds: the lot alone moves a limit by up to 0.3 points. One block for both recorders lowers the bearing by 0.5 and leaves the height. The same weight for cases and ruler then raises the first limit of the bearing by 0.7 and that of the height by 0.3. For the bearing, days that give a steep slope also give a low real part (correlation -0.32 over the draws). For the height this is weak (-0.13) and the rise hardly more than the lot. If the number of ruler days may vary from draw to draw, the height gains another 0.3.
- **Three nights were still cut in two.** The one recorder begins a half-hour at 23:59:56, the other the same one at 00:06:18, so one encounter had two dates. With these put together, and the two AEON recorders of 2023 as one place, the words are the same: bearing 9.2 and 7.0%, height 12.7 and 15.0%.
- The second program draws in the same way with its own code ([output](check-shared.txt), 2,000 draws): the same five words, bearing 8.6 and 7.0%, height 12.7 and 16.0%.

## A quick answer is another matter

The tests look at the minute after A's change. A whale that answers sooner has done most of it before that minute begins. We let B follow on paper, with the errors of reading kept apart by planting from every other click and reading from the clicks between.

| B follows after | Seen by these tests: pace, loudness | So it could copy: pace, loudness |
| --- | ---: | ---: |
| 60 s | 88%, 88% | 3%, 9% |
| 30 s | 44%, 43% | 7%, 18% |
| **10 s** | **15%, 13%** | **20%, 60%** |

The five requests also count how B's change goes with A's change *in the same minute*, without a vote. That slope sees two thirds of an answer after 10 s. After 10 s it leaves at most 6% for the pace, so there a tenth is excluded at each of these delays. For the loudness it leaves about 18%. The last column and this paragraph were worked out after the score. For loudness they are rough, see below. Bearing, height and number were not tried.

## Tried to break it

All planned looks are in [after.txt](after.txt).

- **The pace stands in every row.** Its largest upper end is 5.2%.
- **The bearing hangs by a thread.** Without the largest hundredth of A's changes, those of more than 3.6 degrees, it is 12.3 and 12.6%, and the tenth falls. On the places other than Blake Escarpment alone it falls too (39 and 82%).
- **The height falls in every planned look** at A's last change, also without any one place and with each recorder as the table.
- **Loudness and number lean on Blake Escarpment,** which has 86 to 88% of the cases. At the other places alone loudness falls (20 and 13%), and for the number we cannot tell (15 and 5%).
- **For the number of clicks the two recorders disagree about the ruler.** The real part is 18% if the one is the table and 72% if it is the other. With the first alone, and by the rule of four minutes, the word is "cannot tell". For the loudness it is so with the second alone (9.6 and 10.0%).
- **Does the second recorder see the whale or only the sea?** With another whale of the same minute in its place the real part goes to -3% for the pace, +10% for the bearing, +12% for the height (2 to 21), +4% for the loudness and 0% for the number. In the height, then, a part of what both recorders see is shared by different tracks of the same minute. That would widen its limit further.
- **Where the errors come from.** Two halves of the clicks of one recorder agree on 93% of a change of bearing, the second recorder on 58%. So the error lasts longer than a click, as the [list of known faults](../../tools/known-faults.md) says. In the height it is 83% and 40%. The table gives heights in whole degrees. That alone makes about 0.17 of the 1.46 squared degrees and is not the main cause. At all places the halves agree as well as in these weeks (pace 88 and 87%, bearing 94 and 93, height 82 and 83, loudness 95 and 96). That is a hint that the ruler is alike elsewhere and no proof, as halves do not see slow errors.

## Checked by a second program

[`check.py`](check.py) was written from the plan and shares no code with the first. From the clicks it finds the same 289 pairs of tracks and the same 5,274 readings. From the tables it gets the same cases, slopes and real parts to the last printed digit, upper ends within 0.3 points, and all five words. The same agent wrote both. No person has checked it.

## Limits

- **Nothing here says whether whales follow, hear or answer each other.**
- **<a name="what-the-limits-rest-on"></a>The limits rest on assumptions about the ruler.** They hold if (1) what only one recorder sees is error, (2) the errors of the two recorders have nothing to do with each other, nor with the other whale, and (3) the real part or the error found at one place on 12 days, for tracks that both recorders followed, is the same at all places and years. We can test none of these fully. If the recorders share errors, or fainter whales elsewhere are measured worse, the true limits are higher. If a part of what we call error is real, they are lower.
- What we call error may be a real change that the second recorder hears from another side, above all in the loudness, as the clicks are a narrow beam. There two halves of the clicks agree on 95% and two recorders on 45%. Our plan had taken slow errors of the loudness for unlikely, and the table on quick answers uses this. So its loudness is rough. A listener swims on another side too.
- The cases were chosen knowing that A is followed a minute later. We kept the choice of the requests.
- On made-up whales that do copy a tenth, the rule wrongly says "stands" in 2 to 6.5% of studies ([output](test.txt)).
- Other requests of the series take only pairs nearer than 2 or 3 km ([#5717](https://github.com/DenisSergeevitch/whales2human/pull/5717), [#5719](https://github.com/DenisSergeevitch/whales2human/pull/5719), [#5720](https://github.com/DenisSergeevitch/whales2human/pull/5720)) or forecast one behaviour from another. We did not score them. Where they plant a part of a measured change of pace, height, loudness or number, the real part above says roughly how much more of the real change that is.

## What next

A test for an answer within seconds: take the moment of A's change from the single clicks and look at B's clicks in the 30 s after it against the 30 s before, with the planted answer put into the clicks themselves. The clicks are public. The pace is the best choice, as its ruler is the finest. Another limit on the same minutes is not worth a study.

## Do it again

In the root of the repository. `check.py` needs the standard library alone, `score.py` numpy, `extract.py` also pyarrow.

```sh
python3 -I experiments/next-minute-ruler/check.py                    # as check.txt, 8 s
python3 experiments/next-minute-ruler/score.py count                 # as count.txt
python3 experiments/next-minute-ruler/score.py test                  # as test.txt, 40 s
python3 experiments/next-minute-ruler/score.py score                 # as score.txt, ends with "STANDS"
python3 experiments/next-minute-ruler/score.py shared                # as shared.txt, 40 s
python3 experiments/next-minute-ruler/score.py steps                 # as steps.txt, 30 s
python3 -I experiments/next-minute-ruler/check.py shared             # as check-shared.txt
```

With a folder CLICKS that holds the Parquet files of [the release of T-2986](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), 765 MB, for the first step and the last line only `BLE2018-384` and `BLE2019-705`. **Compare the new ruler with the published one before any score:** the programs read `experiments/next-minute-ruler/both.csv.gz` and would not notice a new file elsewhere.

```sh
python3 experiments/next-minute-ruler/extract.py both CLICKS both-again.csv.gz
gzip -dc both-again.csv.gz > both-again.csv
gzip -dc experiments/next-minute-ruler/both.csv.gz | cmp - both-again.csv && echo "same readings"     # stop here if this line does not appear

python3 experiments/next-minute-ruler/extract.py halves CLICKS halves.csv.gz   # keep it outside the repository
python3 experiments/next-minute-ruler/score.py after halves.csv.gz             # as after.txt
python3 experiments/next-minute-ruler/score.py later halves.csv.gz             # as later.txt
python3 experiments/next-minute-ruler/check.py clicks CLICKS                   # as check-clicks.txt
```

[Checksums of all inputs](inputs.sha256). [both.csv.gz](both.csv.gz) has one line for each minute of a track matched on both: the published value of the one recorder and our reading of the same 60 s by the other.

Recordings: University of New Hampshire and JASCO Applied Sciences, kept by NOAA ([ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [AEON](../../SOURCES.md#s-aeon-aeon-recordings)). Tables and clicks: @lemonleks ([T-2986](../../tools/whale-minutes.md)), on the tracks of @abarsegov. The five tests: @kviz781. The way to measure the error and the rule for one track on two recorders: @rashevskiivv ([T-5544](../../theories/current/true-gap.md)).
