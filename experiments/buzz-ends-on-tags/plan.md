# Plan · Do sperm whales end a hunting buzz less steadily than a long call? A test on 17 tagged whales

26 December 2026, written before we read how these whales end a buzz · @maksim201242 with Claude Opus 5.6

**In short.** We count how often the last gaps between clicks grow step by step, in 188 long calls and in the buzzes of up to 17 whales. If the buzzes do it clearly less often, and none of four common mistakes of the click lists can have made this alone, it is probably the whales. If they do it as often, we have no sign that a steady end is special to calls. *Replay* and *Settings* are for readers who want to count again.

*A tag is a recorder that sits on the whale. Codes like T-2436 are pages of this project, codes like S01 its data, names like sw19_241a single recordings.*

## The question

Sperm whales call to each other in short series of clicks. They also end a chase with a very fast series, a buzz. Both slow down at the end. Most long calls (16 clicks or more) do it step by step: each of the last four gaps is longer than the one before. Most buzzes slow down too, but with steps back ([T-2436](../../theories/current/ending-without-listener.md)). Is that the whales, or did the programs that marked the buzzes make mistakes near the end? In 45 buzzes recorded on the sea floor it was probably the whales, but that is not proven ([T-3287](https://github.com/DenisSergeevitch/whales2human/pull/3287)).

If only calls end step by step, the steady end may be made for listeners. If buzzes do so too, it tells us little about listeners.

**So we ask whales with a tag.** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists the clicks of 150 tags. We take 17 of these whales. We have never looked at how they end a buzz.

## Words

- **Steady:** each of the last four gaps is longer than the gap before it. These are four steps up, read from the last five gaps.
- **Pace:** the median gap in the middle third of a series. **Finished:** the last gap is at least 2.5 times the pace.
- **One mistake forgiven:** an end also counts as steady if any one repair makes it steady, a lost click put back or an extra click taken out.
- **Range:** the two numbers in brackets. The true value probably lies between them (95%).
- **Points:** the difference between two shares. From 61% to 81% are 20 points.

## The whales

**A buzz** has 60 clicks or more, less than 0.2785 s apart (the limit used for the buzzes off Dominica), and a pace of 60 ms or faster. After it the list has no click for at least 1 s. We take these rules from our [next test](../ending-without-listener/next.md), which will mark calls and buzzes in the sound with one program and stays open. We add one rule, a depth of 100 m or more. Near the surface two of the lists hold many fast series that are hardly hunting ([#2066](https://github.com/DenisSergeevitch/whales2human/pull/2066)).

| Sea | Tag and day | Buzzes |
| --- | --- | ---: |
| Norway, 2019 | sw19_241a (29 August), sw19_248b (5 September), sw19_250a (7 September), sw19_253b and c (10 September, one whale), sw19_254a (11 September), sw19_255b and sw19_255c (12 September), sw19_259a (16 September) | 2,145 |
| Mediterranean, 2003 | sw03_247a (4 September), sw03_249a and sw03_249c (6 September), sw03_253c (10 September) | 225 |
| Azores, 2021 | sw21_196a (15 July), sw21_209a (28 July), sw21_211a (30 July), sw21_215a (3 August) | 359 |
| New Zealand, 2013 | pm13_061a (2 March) | 37 |

Together these are 2,766 buzzes. After another 1,755 the whale clicks on within a second. We leave them out and show them apart.

**Left out** are

- the whales off Norway of 2005 to 2017, because we have read their buzz ends,
- all tags off Dominica, because our old table of buzzes comes from there, and we cannot show that a tag is new,
- sw19_241b, sw19_243a, sw19_245a, sw19_248a and sw19_259b, because [T-2964](../buzz-marks/README.md) found these lists short or belonging to another whale,
- all whales with fewer than 20 buzzes.

**Which whales have a vote?** Only finished ends count, and only whales whose list has a finished end in at least 60% of the buzzes. We learned this from the old lists off Norway. Of the 19 with 20 buzzes or more, nine have a finished end in 81% or more of the buzzes and ten in 48% or fewer. Those ten often fall silent in mid-buzz, while the whale clicks on in a second table ([seen.txt](seen.txt)). Off Dominica it is 76% or more for every whale. If the new lists are like the old ones, about eight of the 17 will have a vote.

## The calls

**We cut and measure them like the buzzes,** only with 16 clicks or more. We do not ask how deep the whale was, or if it was silent after the call. A date counts if it has three or more finished calls. A call recorded by two tags counts once.

| Calls | Long calls | Finished, on dates with three or more | Steady |
| --- | ---: | ---: | ---: |
| [S01](../../SOURCES.md#s01-dominica-dialogues), Dominica, marked by people | 100 | 88 on 8 | 88% |
| [S02](../../SOURCES.md#s02-pacific-codas), Pacific, marked by people | 55 | 28 on 6 | 75% |
| [S05](../../SOURCES.md#s05-birth-encounter), Dominica, 8 July 2023, marked by a program that looks for known rhythms, only calls that overlap no other | 83 | 72 on 1 | 86% |
| **Together, each date one vote** | | **188 on 15** | **81% (67% to 94%)** |

## The answer

Every whale with a vote counts the same, and so does every date of calls. **We compare the share of steady calls with the share of buzz ends that are steady once one mistake is forgiven.** In the calls nothing is forgiven. So a single click lost between the others hardly counts against the buzzes. One of the very last clicks can still count.

| Answer | If | What it would mean |
| --- | --- | --- |
| **Less steady, probably the whales** | The calls lie above the buzzes, and the whole range of the difference is above zero. All four mistakes below are excluded. | These whales end a buzz less steadily than whales end a long call. That would not show that anybody listens for the steady end. |
| **Less steady, but ...** | The same, but at least one mistake is not excluded. We name it. | These lists cannot tell the whales from this mistake. |
| **Not less steady** | The average of the buzzes is as high as that of the calls, or higher. | We have no sign that a steady end is special to calls. A difference of about 10 points could still hide behind the forgiven mistake. |
| **Open** | Anything else, or fewer than five whales have a vote. | These lists cannot tell. |

**We look for four mistakes of a list that turn steady ends into unsteady ones.** Each of them leaves something behind near the end. A mistake is excluded if the whole range lies on the right side of the line.

| Mistake | What it leaves behind | Excluded | Lists made up with it | Old buzzes, Dominica | Old buzzes, Norway |
| --- | --- | ---: | ---: | ---: | ---: |
| One click lost now and then | **Double gaps,** about twice as long as their neighbours. We count how many more there are than the numbers of slightly shorter and slightly longer gaps let us expect | below 2 points | 2.8 | 0.0 (-0.7 to 0.7) | -0.7 (-1.4 to 0.1) |
| Several clicks in a row lost | **Long gaps,** more than 2.5 times as long as their neighbours | below 4% | 6.2% | 2.3% (1.5% to 3.1%) | 1.5% (0.6% to 2.6%) |
| Extra clicks | **Split gaps,** two in a row that together are shorter than one normal gap | below 6% | 9.2% | 2.8% (1.6% to 4.1%) | 1.9% (0.1% to 3.9%) |
| Clicks marked one pulse late | **Only small steps back.** A click is a row of pulses up to about 8 ms apart. One pulse late makes the gap before it up to 8 ms longer and the next one up to 8 ms shorter, together a step back of 16 ms at most | deeper steps back in more than 15% of the ends | 11% | 32% (23% to 41%) | 33% (18% to 49%) |

The first two rows are shares of the second to fifth last gaps, the third of pairs of gaps, the last of the ends.

**Second question: where do the buzzes fall behind?** On the sea floor it was mostly in the two steps before the last two (T-3287). We answer only if the first answer is "probably the whales". *The same here* if the calls lead by more in these two steps than in the last two, and the whole range of this extra lead is above zero. *The other way round* if it is below zero. Otherwise we cannot say.

**If our two programs disagree** about the answer, a mistake or the second question, that part is open. Their ranges come from different random numbers and may differ by half a point.

**Also shown, without a say:** every whale. Each sea. All whales but those off Norway. All whales but sw21_211a, because we know a little about it (see below). Days with one vote each, the 17 whales have 15. All whales with five finished ends or more, vote or not. Buzzes after which the whale clicks on within a second, for the whales with a vote.

## What we had seen before

| Read before | Finished ends | Steady | One mistake forgiven | Last two steps up | The two steps before them up |
| --- | ---: | ---: | ---: | ---: | ---: |
| Long calls | 188 on 15 dates | 81% (67% to 94%) | 87% | 89% | 88% |
| Buzzes off Dominica ([S744C](../../SOURCES.md#s744c-buzz-counts)) | 2,668 of 19 whales | 39% (29% to 50%) | 61% (55% to 67%) | 74% | 51% |
| Buzzes off Norway, 2005 to 2017, whales with a vote | 702 of 9 whales | 36% (23% to 49%) | 50% (39% to 61%) | 74% | 47% |
| One whale off the Azores ([S744A](../../SOURCES.md#s744a-azores-click-trains)) | 70 | 74% | 80% | 86% | 86% |

By the rules of this plan both old groups are "less steady, probably the whales", and both fall behind mostly in the two steps before the last two. But we made the rules after we had seen these whales, so they are no test. T-2436 has other numbers for some of the same buzzes, because unfinished ends count there, and because off Norway it read a second table, S243C.

**The closest results** are our own T-2436 and T-3287. None of the 17 whales was read there. @SeiOkami has already looked for double gaps near the end of 2,154 buzzes off Norway and found hardly any ([#2457](../buzz-terminal-gaps.md)). @sergey-nechaev used the same lists as we do to test the forecast of [W01](../../discoveries/closing.md): after a gap of 0.1 s at most two more clicks follow ([T-3316](https://github.com/DenisSergeevitch/whales2human/pull/3316)). It was right for 34 of 36 fast series of hunting clicks of sw21_211a, and for 84 of 217 of all other tags together. Many of these series are probably buzzes by our rule. We have not opened the tables of T-3316.

**Of the new buzzes** we know what stands in [lists.txt](lists.txt): their number, their pace, and how clean their middles are. Apart from the two counts of T-3316 we have seen nothing of the gaps in the last third.

**We expect** "less steady, probably the whales" if twelve whales or more have a vote, and the same answer to the second question as on the sea floor. With about eight votes "less steady, but ..." or "open" is more likely.

Eight AI agents (Claude, like the author) reviewed three earlier versions, which were never public. After the first review we changed the calls, the rules and the program. After the second we added three of the four mistakes, after the third the last three rows of the next table. All this happened without an end of the new whales.

## Can the rules tell?

We made up whales from ends read before, 400 times for each row ([power.txt](power.txt)). First all 17 have a vote, in brackets only eight. In the last eight rows the whales end a buzz as steadily as the calls, but the list makes mistakes in the last twelve clicks.

| Made-up whales | Less steady, probably the whales | Less steady, but ... | Not less steady | Open |
| --- | ---: | ---: | ---: | ---: |
| like the old whales off Norway | **100%** (42%) | 0% (57%) | 0% (0%) | 0% (0%) |
| like the whales off Dominica | **72%** (2%) | 21% (47%) | 0% (0%) | 6% (51%) |
| like the calls | 0% (0%) | 0% (0%) | **92%** (82%) | 8% (18%) |
| as steady as the calls, in the shape of buzzes | 0% (0%) | 0% (0%) | **100%** (100%) | 0% (0%) |
| the same, with the mistakes found off Norway | 0% (0%) | 0% (0%) | 32% (38%) | **68%** (62%) |
| the same, one in five clicks lost | 0% (0%) | **54%** (30%) | 0% (0%) | 46% (70%) |
| the same, 30% lost, two or three in a row | 0% (0%) | **100%** (95%) | 0% (0%) | 0% (5%) |
| the same, an extra click in every fourth gap | 0% (0%) | 30% (13%) | 0% (0%) | **70%** (87%) |
| the same, 30% marked 8 ms late | 0% (0%) | 24% (12%) | 0% (0%) | **76%** (88%) |
| the same, the last click missing in every second end | 0% (0%) | 0% (0%) | 6% (14%) | **94%** (86%) |
| the same, 30% marked 8 ms late **and** one in twenty lost | **51%** (3%) | 12% (23%) | 0% (0%) | 37% (74%) |
| the same, 30% marked 12 ms late | **63%** (6%) | 21% (36%) | 0% (0%) | 16% (58%) |

**The first column is the one that must not lie.** It does not for lists with one of the four mistakes, for the mistakes found off Norway, or for lists that stop too early. **But the last two rows fool it.** A lost click leaves a deep step back, too, and that hides late marks. And clicks marked two pulses late make deep steps by themselves. Such lists would be far worse than those we know. Near the end the two tables off Norway put the same click 3 to 8 ms apart in 4% of the cases, and 8 to 16 ms apart in 0.4%. In the middle of the new buzzes 1 to 35 of 1,000 clicks lie 3 to 10 ms off their place, not 300.

With eight whales the test often cannot tell. With twelve it says "probably the whales" in 91% and 25% of the first two rows. The second question gets the answer of the sea floor in 100% and 70% of these rows (31% and 0% with eight whales), and by mistake only in the last two rows of the table.

## What could still fool us

- **Many late marks,** if a few clicks are lost as well, or if the marks are two pulses late. The last two rows of the table show it.
- **Lists that nobody has checked.** No person's marks were compared with the lists from the Mediterranean, the Azores and New Zealand. T-2964 says that some look short, among them sw03_253c.
- **Clicks that every program loses.** For the old whales off Norway a second table has the same buzzes ([S243C](../../SOURCES.md#s243c-individual-buzz-clicks)). It has none of the 17 new ones. Before the last twelve clicks its times agree to 0.1 ms in 90%, so both tables may come from similar programs, and both can miss the same click. Near the end they often differ: of 604 finished ends 352 have the same last six clicks. Even if we settle the last ten differences of every end in favour of a steady one, with clicks up to 0.15 s after it, only 44% (34% to 54%) of the ends are steady.
- **One careful list is very steady.** The authors of S744A had checked its clicks for lost ones, and its tag sat on the nose. 74% of its ends are steady. Of the 28 other old whales with a vote only one is steadier (82%). This may be the whale, the sea or the care. The four new whales off the Azores can help to tell if it is the sea.
- **Speed.** Most buzzes are faster than most calls. The 54 calls faster than 30 ms are 74% steady, the 134 slower ones 90%. Nine of the 17 new whales buzz at 25 to 30 ms. At this pace 23% of 158 old buzzes off Norway are steady, and 62% of 13 calls.
- **Other whales.** Calls and buzzes come from different whales. The whales off Norway and New Zealand, nine of the 17, are males, the callers off Dominica females and young. The eight whales off Norway belong to the same field programme as most of the old ones there. They were tagged for experiments with naval sonar, and we do not leave out the hours with sonar. We do not know if one of them was tagged before. Apart from sw19_253b and c we count every tag as a whale of its own. For the Mediterranean and the Azores we have no source for that.

## Replay

Python 3.12 with NumPy 2.4, a minute or less for each command. CLALL is `clall.txt` of S429C (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`). CALLS is a folder with `sperm-whale-dialogues.csv`, `pacific_coda_data.csv` and `41598_2025_27438_MOESM1_ESM.xlsx`, BUZZES one with `buzz_clicks.csv` and `buzz_events.csv`. SHEET2 and SHEET3 are the two data sheets of S243C. We found no licence for S429C, so we publish counts for each whale and no click times.

```sh
python3 ends.py lists CLALL                                              # lists.txt
python3 ends.py seen CLALL CALLS BUZZES SHEET2 SHEET3 sw17_196a_data.mat # seen.txt
python3 ends.py power CLALL CALLS BUZZES SHEET2 SHEET3                   # power.txt
python3 ends.py rehearse CLALL CALLS                                     # rehearsal.txt, the whole reading on the old whales off Norway
python3 ends.py read CLALL CALLS public                                  # the new ends
```

[ends.py](ends.py) refuses the last command unless it is told that the plan is public. [check/second.py](check/second.py) was written by three other agents, one after the other, from the words of this plan alone. It will read the same ends.

## Settings

**Series**

- Click times of a tag in order. A time that stands twice counts once. A series ends at the first gap of 0.2785 s or more, in calls too, and the rest of a cut call is dropped. The last series of a list is left out, because nobody knows what follows it.
- Count the n gaps of a series from 0. The middle third runs from number n / 3 up to, but not including, number 2n / 3, both rounded down.
- The depth is the median over the clicks of the buzz with a known depth. A buzz without any is left out.
- sw19_253b and sw19_253c are cut on their own and then added up, also for the 20 buzzes and the 60%.
- "Longer" means longer after rounding to a billionth of a second.
- Calls: all dates of the three tables, with a pace of 60 ms or faster, like the buzzes. In S01 the day of the year in the tag name stands for the date. Two rows of S01 are one call if they have the same day, another tag, the same number of clicks and no gap more than 20 ms apart. The first one stays. In S05 we take only calls that overlap no other row of the same recording. Its longest calls go on after the last column with a name, ICI39, and we read those gaps, too.
- The old buzzes off Dominica begin and end where their table marks them. All other rules are the same, and a buzz with an unknown silence after it is left out.

**One mistake forgiven**

- A lost click: one of the last seven gaps, but not the last, is 1.6 to 2.6 times the geometric mean of a, the gap before it, and b, the gap after it. It is cut in two, the second part (b / a)^(1/3) times the first.
- An extra click: two gaps in a row among the last seven, but not the last two, are together 0.8 to 1.25 times the geometric mean of the gaps on either side. They are joined. The last two gaps have no right neighbour. They are joined if their sum is 0.8 to 1.25 times g² / f, where g is the gap before them and f the one before g.
- The end counts if it is steady as it stands or after any one of these repairs.

**The four mistakes.** Each share is averaged over the finished ends of a whale, then over the whales with a vote.

- Double gaps: the second, third, fourth and fifth last gap, each divided by the geometric mean of its two neighbours. Seen is the share of ratios from 1.8 to 2.2. Expected is the geometric mean of the shares from 1.5 to 1.8 and from 2.2 to 2.5, each per unit of logarithm, times the logarithm of 2.2 / 1.8. The averages over the whales come first, then the expected share. The score is the share seen less the share expected.
- Long gaps: the share of the same ratios above 2.5.
- Split gaps: the four pairs of neighbouring gaps from the second and third last to the fifth and sixth last. The share of pairs whose sum is smaller than the geometric mean of the gaps on either side.
- Deep steps back: the share of ends in which one of the last four steps goes down by more than 16 ms.

**Ranges**

- For each group we draw its whales or dates anew 20,000 times, each with the same weight, and take the middle 95%. Both ends are moved away from the mean by the `factor` of [T-2716](../day-intervals/README.md) for the number of whales or dates, 1.36 for 17 and 1.43 for 15. T-2716 asks for this below about 15 days, we do it for all.
- The range of a difference joins the ranges of both groups like independent errors: its lower end is the difference less the root of (calls less their lower end)² + (upper end of the buzzes less the buzzes)².
- For the second question the share of "last two steps up" is taken from the share of "the two steps before them up" within each whale and each date, before the groups are compared.
- Days with one vote: the mean over the whales of the day. One whale alone has no range.

**Made-up whales** get as many ends as 85% of the buzzes of a new whale, drawn with repeats from one old whale or one date of calls. "In the shape of buzzes" means ends of the old buzzes, drawn so that the four steps go up in the same patterns as in the calls. "The mistakes found off Norway" are the differences between S429C and S243C in the last twelve clicks.
