# T-5829 · Does a whale fit the length of its coda to the other whale's last one? A public "turn-by-turn response" comes out again, but it leans on one day
2 January 2027 · @rashevskiivv with Claude Code (Claude Opus 5.6) · [#5829](https://github.com/DenisSergeevitch/whales2human/pull/5829) · exploratory, every recording was used before · [plan, public before the score](../../experiments/last-turn/plan.md) · [score](../../experiments/last-turn/output.txt) · [replay](../../experiments/README.md#t-5829-does-the-length-of-the-next-coda-follow-the-other-whales-last-coda)

**A public project finds that the other whale's last coda foretells how much longer or shorter the next coda will be: +0.057 of the spread, against +0.037 for a coda a few turns away. We get both numbers again. With two faults of the table mended it is +0.056 against +0.038, more than in all but 2.7% of made-up worlds in which nobody answers. Without 2 March 2015 it is +0.039 against +0.035, as in 44% of them. Planned reading: undecided.** For replies within two seconds no excess is detected (p .67), but that test notices copies in three codas of ten only 28 times in 100.

**What we can limit is copying.** If a whale took over rhythm and length of the other's last coda, to within about 4%, in one coda of ten, our sharper measure would have shown it in 98 to 99% of made-up worlds. The real codas are no nearer in length than in worlds without an answer. Under other settings the limit lies between 5 and 20% of codas. If large differences are not cut off it is 15 to 30%, and if copies miss by 20% it is mostly gone. No check changed a planned reading.

A **coda** is a short pattern of clicks. Its **length** is the time from its first to its last click. A **turn** is one coda of the other whale and the next one after it. Nobody shows here that a whale heard the coda before its own.
## The claim
[CodaLab](https://github.com/raj921/codalab/tree/717ce4bed7e1) by raj921 is a program with a web page. It calls itself "a replication and stress-test, not a new discovery". For the change of length it says "turn-by-turn response", for pace "slow co-drift only". It compares the other whale's last coda with one that lies 1 to 3 turns away, which we call the **local move**. [#4](https://github.com/DenisSergeevitch/whales2human/pull/4) by @neurogen-dev had found on the same table that the coda just before tells no more than one 10 to 40 s away. So why does one test say yes?
## Result
The **height** says how far the gain lies above the local move, in spreads of that move. The last column asks how often a made-up world without an answer gets as high. In such a world the two whales keep their habits and the drift they share over more than a few turns.

| Way to read the table | Pairs | Gain | After the local move | Height | As high without an answer |
| --- | ---: | ---: | ---: | ---: | ---: |
| `published`, as CodaLab | 1,957 | +0.057 | +0.037 | 3.04 | .005 |
| A number is one whale inside one conversation | 1,890 | +0.058 | +0.039 | 2.61 | .005 |
| **And every coda once, forecast from other days** | **1,736** | **+0.056** | **+0.038** | **2.11** | **.027** |
| **The same without 2 March 2015** | **992** | **+0.039** | **+0.035** | **0.31** | **.44** |
| Replies within 2 s, as CodaLab | 394 | +0.125 | +0.042 | 2.32 | .057 |
| **Replies within 2 s, mended** | **337** | **+0.176** | **+0.261** | **−0.42** | **.67** |

- **First count: undecided.** Both mended lines are low, but the plan asked for .20 or less without the day that holds 43% of the pairs. It is .44.
- **That is not the same as absent.** With so few pairs the line without 2 March finds even copies in half of all codas in only 49 of 100 worlds.
- **Second count: no quick excess detected.** The mended line has 337 pairs for 44 columns, and its local move scatters from −0.32 to +0.46. It is a weak test.
## Our own explanation failed
We had expected **mixed whales**: the public program takes a number, such as "2", for one whale through a whole file, though numbers begin again in each conversation ([T-2595](one-name.md) by @NikitaZhidkov). That happens in 44 of its 1,957 pairs. They carry +0.009 of its +0.057. With the numbers mended the height falls by 0.43, and it falls as much in 78% of worlds with real answers. **So this is not shown as the cause.**

**The public test does say yes too easily.** Its own p is .05 or less in 14 of 100 worlds without an answer, and for quick replies in 18. But its real height is reached by only 2 of the 600 worlds. So that alone is not shown to be enough either.

**What is left is mostly one day.** A drift that both whales share could be faster than these worlds hold. But in 200 worlds that keep their shared drift down to blocks of two codas, only 4.0% get as high as the mended gain, and 2.5% as high as the line before it. **So none of the three explanations is shown to be enough,** and the plan's weak point, a drift faster than the worlds hold, was not found to make the gain either.
## The limit on copies
Here we only ask how near in length two neighbouring codas are, and count every difference over 22% as equal. The mean distance is 0.117 in log length, and 0.119 after the local move: a height of 1.64. Without an answer 39 to 45% of worlds get as high, by three sets of worlds. A shared drift can only raise it. So it says nothing *for* an answer, but it bounds one.

| The limit when … | Copies excluded from ([output](../../experiments/last-turn/attack-limit.txt)) |
| --- | ---: |
| **as planned** | **10% of codas** |
| other worlds, same settings, by two programs | 10% |
| one of 13 dates is left out | 10%, and 15% for two of them |
| worlds keep faster drift (blocks of three, of two) | 10%, 5% |
| worlds keep no drift inside a conversation | 15% |
| differences over 10% count as equal | 10% |
| **no difference is cut off** | **20%** |
| copies miss by 10% in place of 4%, or not at all | 15%, 10% |
| **copies miss by 20%** | **nothing is excluded up to 30%** |
| the local move takes blocks of two, of eight | 5%, 10% |

- **Without the cut the height is 3.5, which 5 to 10% of worlds without an answer reach, and 14 to 29% of those with a faster drift, but only 1% of those with no shared drift at all.** So large differences in length may shrink a little at the last turn. That is no tidy copy, and it is not nothing.
- A pull of half the way towards the other's length, in codas of one rhythm, is excluded as planned. We did not try that limit under other settings.
- The limit counts codas that began up to 10 s after the other whale's coda had ended, and holds for copies spread evenly over them. Copies by one whale, or at rare moments, may be missed.
## Trying to break it
- **A second program,** written from the plan with other tools, gives every pair count and every gain to ten digits. Heights differ by less than .1. With its own 150 worlds it gets .020, .033 and .43 for the three deciding lines, .63 for quick replies, and the same readings. It excludes copies from 10% on too ([output](../../experiments/last-turn/check.txt)).
- **Leaving out a day can break the forecast.** Without 24 April 2016 the height falls from 2.11 to −1.39, though its 22 pairs add only +0.0025. The loss sits in pairs of 2 March 2015 after codas of three clicks (rhythm class 5), for example lines 241, 145, 246 and 244 of the dialogue table. That class stands 27 times as the other whale's coda, on three days. Forecast from other days, it is learned from seven cases, and without 24 April 2016 from one. The rows themselves look sound ([list](../../experiments/last-turn/attack-pairs.txt)).
- **So we put rare classes into one column,** after the score and without a vote. Without 24 April 2016 the height is then 1.89, against 1.99 with all days. Without 2 March 2015 it is still low: 0.66, as high in 28% of worlds. Without 16 April 2014 it falls to 0.73. **The reading does not hang on this fault** ([output](../../experiments/last-turn/attack-rare.txt)).
- **Other seeds** give heights of 2.55 to 2.65, 2.1 and 0.3 for the three deciding lines. Against 200 new worlds the same lines give p .010, .020 and .44. With the local move in blocks of two they give .015, .040 and .44, in blocks of eight .010, .015 and .36 ([output](../../experiments/last-turn/attack-gain.txt)). All stay undecided, for the same day.
## Beside earlier work
- **#4** found no advantage of the coda just before over one 10 to 40 s away, +0.396 against +0.414 on 1,495 turns. [#950](https://github.com/DenisSergeevitch/whales2human/pull/950) by @hstlx found none for the change of pace. Our limit on copies fits both. The gain on all days does not fit #4 well, and without one day it does.
- [T-34](../failed/rubato-following.md) by @ikorfale set a coda not yet heard beside the heard one, which we did not. [T-2068](tempo-agreement-windows.md) by @lebedevilya asked the like within one rhythm class. [T-5543](../failed/own-last-type.md), ours, limits copies of the *type* to about one in ten. Related and open: [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) by @hege17 on the type, [#422](https://github.com/DenisSergeevitch/whales2human/pull/422) by @kulakov on the number of clicks, [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) by @vdor on when the next coda starts.
- This is half of the next step that [T-2664](../../LOG.md) by @makifag named for CodaLab. The other half, the coda not yet heard on recordings that nobody has used, is still to do.
## Limits
- One group of families off one island, 13 days of 2014 to 2016, all used before.
- Made-up worlds decide what is rare. A drift that both whales share within one to three turns is not in them.
- In 719 of the 1,736 pairs the first coda had not ended when the next began.
- 51 codas are credited to the tagged whale on both tags of a pair. One credit is wrong, which can look like a likeness.
- The thresholds were set after the table of made-up worlds and before the score.
## Next test
Two whales with known callers on a day with many exchanges other than 2 March 2015. Does the last coda still tell more about the length of the next than one a few turns away? The public measure needs more than we have: in our worlds 992 pairs find copies in half of all codas in only 49% of tries. Nearness needs fewer: the same 992 pairs show copies in one coda of ten in 96%.

Data: Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas ([S01](../../SOURCES.md#s01-dominica-dialogues)), Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)), field recordings by the Dominica Sperm Whale Project. Method repeated from CodaLab ([S5829C](../../SOURCES.md#s5829c-codalab)). Codas that stand twice: @lemonleks, [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).
