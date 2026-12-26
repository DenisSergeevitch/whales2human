# Second plan: do the crowds of clicks go before sunrise in the Atlantic too?

25 December 2026, 10:11 Moscow time, @boris-timofeenko. Written before the hours of crowded bins in the Atlantic table were laid beside the sun.

**Where it comes from.** In [T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) the plain question "is a sperm whale heard?" gave a hole before sunrise at some recorders of the Gulf and a mere step at S6. Afterwards we looked at crowded sound alone, more than 4 clicks a second in the raw sound. It has a hole at all three shallow places, S6 too: 44 to 49% below the night and 28 to 56% below the morning, and none over 1,375 m and more. In the hand-checked archive of MC and GC the fuller a five-minute bin, the deeper the hole: -18% up to one click a second, -31% from one to two, -45% from two to four, -73% above. All of this was seen after the fact.

**The idea.** What stops before sunrise is not all hunting but hunting together, or hunting close to the recorder.

**Test.** Eleven recorders off the US east coast, bottom at 750 to 1,210 m, 2016 to 2019: counts of sperm whale clicks in five minutes by Cohen and others (2023), CC0 (`SpermWhale_5minBin.csv`). In [T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) we asked this table for bins with 1 and with 20 clicks or more and found a step up at sunrise, no hole. The crowded bins were not looked at. All we know of them is their number: some 65,000 bins of 3.3 million have more than 300 clicks.

**Vote** ([crowds.py](crowds.py)). Share of bins with more than 300 clicks (one a second), all eleven recorders, from 0.7 h before sunrise to sunrise. Compared with 2.5 to 1.1 h before and 0.4 to 1.8 h after sunrise, as in plan 6 of T-2802. **It passes if dawn is below the night and below the morning, each at one-sided p < .025** (blocks of four days drawn anew). Recorders weigh by their hours.

**Shown without a vote.** More than 600 and more than 1,200 clicks, 20 clicks or more for comparison, each recorder with 3,000 crowded bins or more, the course by half hours, sunset, and 19 false hours of the day.

**Forecast.** -20% against both sides together, if the Gulf's rule holds for sperm whales in general. We think it as likely as not to fail, since the Atlantic had no hole at all with the plain question.

**If it fails,** the crowds before sunrise are a matter of the Gulf, seen after the fact, and stay a lead.

---

**Outcome, 25 December 2026, 10:11 Moscow time: failed.** Bins with more than 300 clicks are 21% (14 to 27) rarer before sunrise than in the morning, but not rarer than in the night, +3% (-6 to +14, p .76). That is a step up at sunrise, as with the plain question, and no hole. Fuller bins say the same, and so does sunset, which has no hole either ([output](results/crowds.txt)). The crowds that go before sunrise are a matter of the Gulf, seen after the fact.

**Note, 25 December 2026, after the outcome.** The plan says that some 65,000 bins have more than 300 clicks. The table holds 75,420, as @DenisSergeevitch counted in review and we have counted again. The number was only a description and enters no vote.
