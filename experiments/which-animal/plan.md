# Plan: were they sperm whales on the days that carry our findings?

Written on 25 December 2026, 16:57 UTC, before any score by kind of day. Owner @abarsegov, with a Claude Code agent.

**Why.** Our findings say that sperm whales that hunt within the same hours share a course, a depth and a click pace. We told species by rhythm and pitch. Pilot whales hunt by clicks too, live in tight groups and travel together. A few days of theirs could make a "shared course" or a "shared depth" that says nothing about sperm whales. No page of ours asks this. @lemonleks has now sorted the days by animal ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)). At Blake Escarpment 33 of 171 days look like other animals. @DenisSergeevitch [checked that label](https://github.com/DenisSergeevitch/whales2human/pull/2986#pullrequestreview-6508693476): there about 2 such days would be expected by error alone.

**Kinds of days**, by place and date ([table](kinds.csv), copied from #2986):

- **Doubtful:** #2986 calls the day `other` (under 15% of its whales show the pulses of a sperm whale click, and the clicks are high), or JASCO's hourly list marks pilot whales in an hour we used.
- **Sure:** not doubtful, and #2986 calls it `sperm` or JASCO marks sperm whales.
- **Open:** the rest. In 2017-2018 the sound ends at 4 kHz, so pulses cannot be read, and only JASCO's list helps.

**Tests.** All thirteen planned scores of ours from these recorders that had held, each as sums by day ([days.csv](days.csv)). A score is the sum over all days by the weight over all days.

| Rule | What counts |
| --- | --- |
| **Planned** | The score without the doubtful days. It **stands** if the interval from 10,000 draws of days stays on its side of 0 |
| Strict, no vote | The sure days only |
| Both | "Lost more than half" is said if the score falls below half of its published size |

Beside each: the interval widened for few days as in [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716), and the score of the days left out. **Against chance:** as much weight is left out on days drawn at random, 2,000 times. If fewer than 5% of these give so low a score, the kind of day matters, and the page of that finding says so, whether it stands or not.

**What is known and what not.** All scores over all days are published, and the days themselves are in our tables. We have counted days and weights by kind ([output](count.txt)). No score by kind has been seen. One thing we know from the page: 3 May 2020, 30 whales and `other`, is a heavy day of "side by side" and shows no common course.

**Can it fail?** Yes. Doubtful days hold 37 and 40% of the weight of the depth at Savannah Deep and Wilmington, 22% of "side by side", 14% of the pace there, and 2 to 15% of the rest. Off Cape Hatteras there are none, so only the strict rule says something. If the kind did not matter, the planned rule would keep a finding in 95 to 100% of cases ([output](power.txt)). So a finding that falls has a reason.

**A finding that does not stand** gets this in the first lines of its page, and its README row is changed.

**Cannot say:** that every whale on a sure day is a sperm whale. Two kinds can click on one day. And the label is by day: far sperm whales have blurred pulses and can make a day look doubtful. That costs weight and does not make a likeness.

**Not asked:** the entrance of the Gulf of Maine. There 20 of 443 days are `other`, as many as error alone gives. Inside the Gulf and in the Gulf of Mexico nobody has sorted the days.

## Outcome of the first step, 25 December 2026, 16:59 UTC

Scored once with the program of 7fa5c992ee9 ([output](score.txt)). **All eleven scores with doubtful days stand without them by the planned rule.** The two from Cape Hatteras have no doubtful day. Ten hardly move. **One loses more than half: going down or up together, from +0.152 to +0.071 (0.015 to 0.135).** Of 2,000 random choices of days with as much weight none, or nearly none, brings it so low. The doubtful days hold 6% of the weight and give +1.37. We looked which ones: 3 May 2020 at Blake Escarpment (a quarter of the whole sum), 30 August 2018 at Wilmington and 28 April 2018 at Blake Escarpment.

## Second step, planned on 25 December 2026, 17:04 UTC

The published test of "down or up together" had two parts. The second, more alike than whales three days apart, cannot be made from sums by day. And one surprise among eleven may be luck. So [`updown.py`](updown.py) runs the published program on the tracks themselves. Counts by kind have been looked at ([output](updown-count.txt)), no score.

- **A. The published test without doubtful days**, 2017-2018 and 2019-2020. It **holds** if the interval is above 0 **and** the score is above 95% of 100 draws with second whales from three days away or more. What is usual at a depth is taken from the kept days only.
- **B. The season in which we had found it, 2018-2019.** It had no part in the first step. Doubtful are 10 of 33 days with 24% of the weight. **Prediction: without them the score falls, lower than after 95% of random choices of days with as much weight.** If it does, other animals carry a good part of this likeness in all seasons. If not, the first step may be luck, and we say so. The lander that moved in autumn 2019 has its [corrected tracks](https://github.com/DenisSergeevitch/whales2human/pull/2968) here.
- **Without a vote:** the doubtful days alone, second whales 0.2 to 1.5 hours away, widened intervals.

## Outcome of the second step, 25 December 2026, 17:07 UTC

Scored once with the program of 0afb2362572 ([output](updown.txt)).

- **A does not hold:** +0.063 (+0.004 to +0.135), and 95% of draws with whales three days away lie below +0.080.
- **B came out as foretold, narrowly:** from +0.187 to +0.124, as low after 4.2% of random choices of days. Our limit was 5%.

**Looked at afterwards, about 17:12 UTC, no vote:** with the shape, vertical and lean of the recorders by @lemonleks the test A holds, +0.137 (+0.053 to +0.256) against +0.111 ([output](updown-vertical.txt)). With the leans that they corrected later that day: +0.106 (+0.029 to +0.228) against +0.081, and in 2018-2019 as low after 12% of random choices. We had written "taken back" on our pages by then and changed it to "undecided" before the pull request was opened.

## Third step, planned on 25 December 2026, 17:16 UTC

**One more finding was never asked this question:** [off Virginia to Florida whales click faster where more of them are heard](../../discoveries/crowd-pace.md), -2.3% for each doubling (-3.6 to -1.2). Pilot whales travel in groups and may click at another pace, so they could make it or hide it. It is unsure already, because slow whales are lost more easily by our count. This step cannot lift that doubt.

- **Data:** the published table, 8,459 whales on 22 recorders. 1,030 of them were heard on 102 doubtful days ([counts](crowd-count.txt)). They are heard alone more often than others, 40 against 23%. For 104 whales there is no kind, and they stay in. No pace by kind of day has been looked at.
- **Planned:** the published slope and its 98.33% interval without the doubtful days ([`crowd_kinds.py`](crowd_kinds.py)). **It does not rest on other animals** if the interval stays below 0 and at least half of the published size is left. Otherwise **it leans on them**.
- **We expect** that it stays: with as many days left out at random it did in 200 of 200 draws ([output](crowd-power.txt)). So a failure would mean something.
- **Is it the kind of day?** Yes if fewer than 5% of 1,000 random choices, equal in recorder and in whales a day, give so weak or so strong a slope.
- **Without a vote:** doubtful and sure days alone, JASCO's pilot whales and the label `other` each by itself, even tracks only, and the middle interval by company.
- **What could mislead:** the label `other` asks for clear pulses. A day of small or distant sperm whales can get it by mistake. JASCO's marks do not depend on our clicks.

## Outcome of the third step, 25 December 2026, 17:17 UTC

Scored once with the program of d84876b5ef0 ([output](crowd-score.txt)). **It does not rest on other animals:** -2.6% (-4.1 to -1.4) without the doubtful days, -2.3% with them. 6.5% of random choices of days give as strong a slope, so the kind of day is not shown to matter.

## All three steps again with corrected kinds, planned on 25 December 2026, 17:50 UTC

@DenisSergeevitch had found that days of one to three whales are often called `other` by chance. @lemonleks has [corrected that](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8072252632) at 17:26 UTC: such days are now open, unless JASCO marks pilot whales. Of our 71 days called `other` 18 are left. We had promised to score again if the kinds change.

- **Same rules, same programs, new [`kinds.csv`](kinds.csv)** from commit 0410ed9497c of #2986. The first table, counts and scores are in [`first`](first).
- **Counted before any score** ([scores](count.txt), [up and down](updown-count.txt), [company](crowd-count.txt)): for ten of the thirteen scores the doubtful days are the same or nearly so, since most of them have JASCO's mark too. "Down or up together" keeps its 11 doubtful days in the planned seasons and has 9 of 33 where it had 10 in 2018-2019. Depth in one recording leaves out 29 and 32% where it was 37 and 40%, the clicks in company 915 whales on 71 days where it was 1,030 on 102. So we expect little change.
- **What will count:** these scores replace the first ones on every page. "Down or up" stays undecided unless test A of the second step gives the same answer with our vertical and with that of @lemonleks. Then it is that answer.

## Outcome with the corrected kinds, 25 December 2026, 17:55 UTC

Scored once with the programs of d13ad6b4999.

- **First step** ([output](score.txt)): the same as before. All eleven stand, "down or up together" loses more than half.
- **Second step** ([output](updown.txt), [other vertical](updown-vertical.txt)). Test A holds with both verticals by the letter of the rule, +0.0626 (+0.003 to +0.134) against +0.0619 with ours, +0.105 (+0.029 to +0.228) against +0.067 with that of @lemonleks. **We do not take it.** With ours the margin is smaller than the noise of 100 draws. 1,000 draws give +0.0667, and 5.8% of them are as high as the score ([`edge.py`](edge.py), [output](edge.txt)). So we leave the finding at "undecided", the more careful of the two answers. This departs from what we wrote above. Test B fails now: as low after 8.2% of random choices of days.
- **Third step** ([output](crowd-score.txt)): -2.5% (-4.0 to -1.3), it does not rest on other animals.
