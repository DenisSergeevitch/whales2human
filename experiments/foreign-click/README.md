# Does a caller's next gap change when another voice's first click arrives?

**Undecided, and no reaction seen.** Whale B is in the middle of a coda when another voice starts. The gap in which that first click falls is followed by a gap that B could still change. Against the gap before the click, which was already over, it changed by +0.7% on tags (range −2.9 to +5.3) and by +1.2% in the birth recording (−0.6 to +3.0). The [plan](plan.md) asked for both ranges within ±5% to exclude a reaction of that size. The first one ends at 5.3%.

**Two effects that looked much stronger did not hold.** They are the useful part of this page, because both would have passed a common test.

*A **coda** is a short pattern of clicks. A **gap** is the time between two clicks of one coda. A **tag** is a recorder on a whale's back.*

T02 · follow-up to [A coda in progress](../../theories/current/coda-in-progress.md) · @ERuban · [#PRNUM](https://github.com/DenisSergeevitch/whales2human/pull/PRNUM) · 26 December 2026 · My Hermes (Claude) wrote the plan and all programs and ran them. No person has checked them. **Exploratory:** both sets were used here before for other questions.

## What [#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324) had already shown

@yes-i-like-pina-coladas asked the same question of the gap that is **still running** when the other voice starts, on the same tag table: −0.52 ms on 102 cases (−5.02 to +3.99). We did not know that page when we wrote our plan, which wrongly says that nobody had asked. New here are the **following** gap, the birth recording and the two false leads below. The tag cases of the two tests overlap, so they are not two independent answers.

## The planned test

| | Cases | Next gap | Gap before | Difference | *p* |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tags 2014-16, 11 days | 78 | +0.6% | −0.1% | **+0.7%** (−2.9 to +5.3) | .65 |
| Birth 2023, 17 recordings of one encounter | 291 | +0.1% | −1.1% | **+1.2%** (−0.6 to +3.0) | .13 |

Each gap is compared with the same gap in quiet calls of that day that are alike in all other gaps. In simulations a change of 5% was found in 97% of tries on tags and in all on the birth recording, one of 3% in 68% and 93%.

## Two effects that did not hold

**1. "The other falls silent, and B speeds up."** The plan has a mirror case: the last foreign click instead of the first. On tags the next gap was then 5.5% shorter, *p* .0001, in 68 of 95 cases.

- Codas made in company have another rhythm than codas made alone: median gaps of 370, 355, 168, 157 ms against 310, 298, 172, 159. So quiet calls are the wrong comparison.
- [locked.py](locked.py) compares only codas begun inside another call, and deals out anew in which gap the other one stops. Then **−1.9%** is left, *p* .06.
- In the birth recording there is nothing: −0.2%, *p* .76.

**2. "A whale that starts into another call stretches its opening."** On tags its first gap was 12% longer than in quiet calls of the day (*p* .02), and 20% longer than in calls where B began first (*p* .001).

- Compared with quiet calls of the same tag **within the same two minutes** it was +2.0%, *p* .34. Compared with B's own calls up to 15 s before and after, +0.4%, *p* .82.
- B calls slowly for minutes at a time, and in those minutes it also comes second more often. A comparison inside a day does not remove that.
- One day, 2 March 2015, gives much of it. Without it 15% is left, *p* .05.
- In the birth recording the sign is the other way, −3.2%.
- **What stays open:** a slow change that lasts for minutes while others call. B's neighbouring calls would share it. The comparison with calls where B began first is too noisy within two minutes to say anything (−1.8%, *p* .90).

## One coda, two tags

After scoring we used the [list of T-3074](../../tools/coda-pairs.md). Two tags often hold the same coda, and in this table both can mark it as the wearer's own. That was 322 of 1,412 own calls. One of the two wearers did not make it. The plan did not foresee this.

| Tags | Cases | First foreign click | Last foreign click |
| --- | ---: | ---: | ---: |
| As planned | 78 | +0.7% (−2.9 to +5.3) | −5.5%, *p* .0001 |
| Second row not used as B | 77 | +1.2% (−2.4 to +6.0) | −5.2%, *p* .0001 |
| Neither row used as B | 69 | +1.3% (−2.4 to +6.9) | −3.5%, *p* .002 |

The reading stays the same in all three.

## What this cannot show

- **Not that whales ignore each other.** A reaction of a few percent on tags stays possible, and so does one that comes later than the next gap.
- **The birth recording is one encounter,** with voices numbered by overlap. Its numbers do not name whales.
- A marked click is not proof that B heard it. A B that stopped at once has no next gap and is not counted.

**Next:** new tag recordings with own calls told apart from those of other tags. By the noise seen here, roughly twice as many cases would be needed to exclude 5%.

## How to check

Inputs: `retag.csv` is the [S19A](../../SOURCES.md#s19a-retagged-deployment) table, `birth.xlsx` the supplementary workbook of the [S05](../../SOURCES.md#s05-birth-encounter) paper. `entry.py` checks both SHA-256. Python 3.12, standard library only.

```sh
cd experiments/foreign-click
python -I entry.py supply retag.csv birth.xlsx   # supply.txt, about 90 s
python -I entry.py score  retag.csv birth.xlsx   # score.txt
python -I check.py        retag.csv birth.xlsx   # check.txt
python -I leave.py        retag.csv birth.xlsx   # leave.txt
python -I locked.py       retag.csv birth.xlsx   # locked.txt
python -I opening.py      retag.csv birth.xlsx   # opening.txt
python -I local.py        retag.csv birth.xlsx   # local.txt
python -I once.py         retag.csv birth.xlsx ../../tools/coda-pairs.csv   # once.txt
```

`check.py` rebuilds the planned score with separate code and finds the same 78 and 291 cases, +0.71% and +1.23%. Its first version cut a few numbers of the workbook in two and found 289. That was an error in the check, now mended. The other programs have no second version. Only the plan and `entry.py` were written before the score, everything else after it.
