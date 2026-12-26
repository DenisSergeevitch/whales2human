# T-2799 · When one sperm whale comes back, the whale once photographed beside it is often there that day too

**Yes, by the rule fixed before the score, for days and for years.** Two named whales are photographed side by side off the Azores. On the later days on which one of them is photographed again within two weeks, a given side-by-side whale is photographed too, somewhere off the Azores, on about **33%** of them. For a whale that was there on the same first day but at least 8 km away it is **13%**. After eight months or more it is still **22% against 9%**.

**So whales seen side by side often belong to the same lasting set of whales.** That such sets live off the Azores, and that their company fades slowly, [was measured before](#credit). New here are the comparison with a far whale of the same day, and the check that it holds when the first whale is seen 8 km or more from its first place. The two-week number alone does not show a lasting set ([note of 25 December](#two-notes-from-later-studies)).

**"There that day" is not "beside it".** Over two weeks the side-by-side whale is also beside the first one more often. Over years we see no clear difference: once both are there, they are side by side about as often as two whales that were far apart (34% and 31%).

**It does not show that one whale follows the other.** There is no sound in these data.

@NikitaZhidkov with Claude Code (Opus 5.6) · [#2799](https://github.com/DenisSergeevitch/whales2human/pull/2799) · 25 December 2026 · [plan, public before the score](../../experiments/comes-back-too/plan.md) (`f9dc795d6`) · [output](../../experiments/comes-back-too/score.txt) · [checks after the score](../../experiments/comes-back-too/after.txt) · [checks after the reviews](../../experiments/comes-back-too/after_review.txt) · [replay](../../experiments/README.md#t-2799-comes-back-too) · [what the reviews changed](#what-the-reviews-changed)

## How it was asked

A sperm whale's tail has notches of its own, so a photograph gives it a name. [Happywhale](../../SOURCES.md#s2799h-named-sperm-whales-off-the-azores) holds 6,193 such photographs from the Azores, of 2,629 whales on 1,712 dates.

- **Near:** photographed within 30 minutes and 3 km of whale A.
- **Far:** photographed on the same day at the same island group, but always 8 km or more from A.
- **The question:** on a later day on which A is photographed, is the near whale photographed too? Is the far one?

Season, weather and the days with a camera are the same for the near and the far whale. Both had to come from the same collection of photographs. The boat may differ.

A **case** is one whale A on one first day, with at least one near and one far whale. The share is taken over A's later days, then over its near (or far) whales, then over the cases.

## Result

| | 1 to 14 days later | 251 days or more later |
| --- | ---: | ---: |
| Cases, first dates | 196, 97 | 419, 165 |
| **Near whale photographed the same day** | **33%** | **22%** |
| **Far whale photographed the same day** | **13%** | **9%** |
| Difference, 97.5% range | **+21 points** (+12 to +33) | **+13 points** (+8 to +18) |
| Names exchanged within the day | +1 point, p .0002 | 0 points, p .0002 |
| Only when A is 8 km or more from its first place | +19 (+10 to +33) | +14 (+9 to +19) |
| *its cases, first dates* | *151, 82* | *381, 156* |
| Beyond each whale's own rate | +20 (+10 to +34) | +13 (+6 to +18) |
| *its cases, first dates* | *190, 93* | *320, 131* |
| Verdict of the plan | **YES** | **YES** |

- **Counted by cases:** at least one near whale came again in 123 of 196 cases (63%) and 294 of 419 (70%). For far whales it was 72 (37%) and 169 (40%).
- Near is 2.6 and 2.4 times far. The plan asked for twice in the estimate. The range also allows a little less than twice.
- **The row on the own rate uses fewer cases.** The program drops later days on which the collection of the first day took no named photograph. The plan does not say so. Without that rule all 196 and 419 cases stay, and the row reads +18 (+9 to +31) and +13 (+8 to +18).

**The plan's text alone gives other counts.** 116 remarks name two collections, for example "DBUAC-#. Picture by João Quaresma". The program reads DBUAC last, the plan lists it second and does not say which one counts. We found this after the score. Read in the order of the plan:

| | 1 to 14 days | 251 days or more |
| --- | ---: | ---: |
| Cases, first dates | 204, 100 | 430, 170 |
| Near, far | 35%, 13% | 22%, 9% |
| Difference, 97.5% range | +22 (+13 to +35) | +13 (+8 to +18) |
| Verdict of the plan | YES | YES |

Our [second program](../../experiments/comes-back-too/check.py) gives the counts of the first table, but it was written by the same agent and shares that unwritten order. The [reviewer's program](../../experiments/comes-back-too/review_check.py), written from the plan's text, gives those of the second table, and those of the first once DBUAC is read last. The plan also lists Rita Ferreira as a source. None of the rows from the Azores carries her name.

## Two notes from later studies

*Added 25 December 2026. Both studies are open pull requests of the same owner. No planned number and no verdict changes.*

- **The factor of two hangs on how first days are weighed.** Our plan (rule 8) lets every first day count about alike, and the program does that. [#2828](https://github.com/DenisSergeevitch/whales2human/pull/2828) also let a first day count for as many whales as are seen again from it. Then near and far are 41% and 24% within two weeks, 23% and 12% over years. The difference stays above zero (+17, 97.5% range +5 to +30, and +11, +7 to +16). But near is only 1.7 and just under 2 times far, and our YES asks for at least twice. So with that other weight both would lose their plain YES.
- **A two-week yes alone does not show a lasting group.** [#2857](https://github.com/DenisSergeevitch/whales2human/pull/2857) ran the same rule on named blue whales off the US West Coast, which are mostly described as living alone or in short company. Within two weeks they pass it too, though only just (23% against 7%). After 251 days or more they show no link (2.0% and 2.0%), where the sperm whales have 22% against 9%. So what speaks for a lasting set here is the number over years, not the one over two weeks.

## There the same day, or side by side?

Counted after the score, points with 97.5% ranges.

| | Near | Far | Difference |
| --- | ---: | ---: | ---: |
| **1 to 14 days:** photographed side by side with A again | 12.9% | 1.7% | +11 (+6 to +21) |
| Of the days on which both have a place and time, side by side (49 cases, 21 dates) | 36% | 11% | +25 (+7 to +51) |
| **251 days or more:** photographed side by side with A again | 7.9% | 2.3% | +6 (+4 to +8) |
| Of the days on which both have a place and time, side by side (130 cases, 56 dates) | **34%** | **31%** | **+3 (−5 to +13)** |

Over years the near whale is beside A more often mainly because it is *there* on the same days more often. Once both are there, the first day tells us nothing clear about who is beside whom. So the result for years reads "they come back to the islands on the same days".

## How it fades

| Days later | First dates | Near | Far | Difference, 95% range |
| --- | ---: | ---: | ---: | ---: |
| 1 | 35 | 29% | 16% | +13 (−2 to +39) |
| 2 to 3 | 50 | 27% | 8% | +20 (+9 to +32) |
| 4 to 7 | 47 | 34% | 13% | +21 (+9 to +40) |
| 8 to 14 | 54 | 31% | 12% | +19 (+7 to +32) |
| 15 to 60 | 77 | 15% | 10% | +5 (0 to +11) |
| 61 to 250 | 35 | 7% | 1% | +6 (−1 to +15) |
| 251 to 800 | 134 | 26% | 12% | +14 (+7 to +20) |
| 801 to 1,600 | 127 | 22% | 11% | +11 (+6 to +17) |
| more than 1,600 | 143 | 17% | 7% | +10 (+6 to +14) |

No fading is seen within two weeks. Over years the share sinks slowly.

**The fading itself is not new.** The usual tool is the *lagged association rate*: the chance that two whales seen together are together again after a given time ([Whitehead 1995](https://doi.org/10.1093/beheco/6.2.199)). Off the Azores [Antunes (2009)](https://research-repository.st-andrews.ac.uk/handle/10023/827) found it fairly level for about 100 days, then falling, but never down to chance. [Van der Linde and Eriksson (2020)](https://doi.org/10.1111/mms.12617) found it stable for about 400 days off São Miguel. Our table dips from 15 to 250 days, where theirs stay fairly level at first. That dip rests on few dates, and earlier days show only a small one (23% and 25%), so we make nothing of it. Only 45 of our 6,193 photographs are from 2007 or before, so they are nearly all different from those of Antunes. The photographs off São Miguel may partly be the same.

## What else could explain it

| Other explanation | What we see |
| --- | --- |
| Both are simply still in the area | The far whale would come back as often. It does not |
| Each whale has its own place and boats go there | The link stays when A is seen 8 km or more away. In made-up seas of this kind the plan's rule never said yes in 400 runs |
| Some whales are photographed often | The link stays beyond each whale's own rate |
| One whale has two names in two collections | Both whales share a collection. With all collections mixed: +21 and +15 points |
| The meeting began the company | Not needed, see below, but the evidence is weaker than we first wrote |
| **They keep together because they like the same moving food** | **Not excluded** |
| **Someone who has just found A looks harder for its known companion** | **Not excluded.** It would raise the near share in every row |

**Looking back in time.** *Earlier* days give nearly the same difference: +16 points for days, +12 for years. We first took this as a sign that the company was older than the meeting. But it is partly the same meetings counted from the other end. In 175 of 244 such earlier days (72%) for days, and 1,178 of 1,655 (71%) for years, the two whales had already been near each other by then. So we counted a pair only on the first day on which it is on record as near (after the score, 97.5% ranges):

| | Later days | Earlier days |
| --- | ---: | ---: |
| 1 to 14 days | +17 (+6 to +30) | +9 (0 to +20) |
| 251 days or more | +12 (+6 to +18) | +6 (+3 to +11) |

Near stays above far on earlier days, for the two weeks only just. That still speaks for company older than the first recorded meeting. Earlier days come out lower by construction: a day on which the two were near each other cannot be among them. So the gap between the columns does not show that meetings make company.

## The far whale is no stranger either

This was seen only after the score.

- **One far whale in four or five is of A's own family.** A "family" here is all whales linked by standing near each other on two dates or more. That holds for 100 of 404 far whales (25%) in the days cases and 190 of 958 (20%) in the years cases. Without them far falls to 5% and 4%, and near stays at 31% and 21%. Families are built from all dates, later ones too, so this describes the far group and tests nothing.
- **Whales that were not there that day return with A far less.** Years later a far whale is photographed on 9% of A's days. For whales named at the same islands within 30 days of the first day, but not on it, that is **0.9%**. They were not matched for how often they are photographed.
- **Far whales photographed within one hour of A** return with it in 17% and 19% of cases, and near is then not clearly above far: +19 points (just below 0 to +39) and +7 (−4 to +18), on 22 and 30 dates. Such a whale was probably photographed from another boat. With the planned stricter rule, far too wide for one moving group, the difference is clear: +23 (+8 to +38) and +16 (+9 to +24).

So being there on the same day already says much, even at 8 km. A group may spread that wide or cross that distance within a day. Our difference between near and far is probably smaller than the one between companions and true strangers.

## Does it hang on a few whales?

**The cases are concentrated.** The three largest families hold 112 of the 196 days cases (57%) and 175 of the 419 years cases (42%). Leaving out any one family still gives at least +18 and +12 points.

Chosen after the score, near minus far with 95% ranges:

| Left | Days | Years |
| --- | ---: | ---: |
| Without the three families with most cases | +25 (+13 to +39) | +12 (+6 to +19) |
| Only whales A seen on fewer than 20 dates | +24 (+10 to +38) | +12 (+5 to +18) |
| First days up to 2013 | +20 (+8 to +32) | +9 (+4 to +13) |
| First days from 2014 | +22 (+7 to +41) | +17 (+10 to +24) |
| Photographs of Lisa Steiner | +14 (+2 to +28) | +13 (+4 to +23) |
| Photographs numbered DBUAC | +23 (+12 to +35) | +11 (+8 to +16) |
| A seen later by another collection than on the first day | +13 (+3 to +32) | +12 (+8 to +16) |

It does not hang on them. In 21 of 41 families near is above far for days, in 6 below, in 14 equal. For years 43, 16 and 55.

## As a forecast

For every later day with named photographs we forecast whether B is seen, from the days gone by, the number of other whales named that day and B's number of dates so far. Then we add whether A is seen. Each later year was forecast from the other years. This is the score of [T-2544](../failed/companion-gain.md): the part of the squared error that goes.

| | 1 to 14 days | 251 days or more |
| --- | ---: | ---: |
| A was near on the first day | **14%** (10 to 18) | **2.4%** (0.5 to 4.0) |
| A was far | 2.8% (0.9 to 4.3) | 0.6% (0.1 to 1.0) |

In T-2544 the last dive move of a companion took off +1.2% (−1.0 to +3.5) as scored, and +0.5% (−1.5 to +2.6) when trained as its plan says. Both ranges include zero. Moves down alone stayed undecided: +4.3% (−1.2 to +11.7) as scored and +2.4% (−1.9 to +8.3) when trained as planned. (The second number was added on 25 December 2026 after a review by @DenisSergeevitch.) So within two weeks a companion's *presence* tells more than its last *move* was shown to tell there. For years the ranges overlap and nothing can be said. The two are different questions on different whales, and here A is seen on the same day that is forecast, not before.

## Limits

- **Three whales in four were seen on one date only** and tell nothing here.
- "Not seen" means not photographed, not named or not sent in. The true shares are higher than 33% and 22%. We tried to measure by how much, from whales photographed twice on one day (11%, 28 dates). That failed, since people mostly send one picture of a whale per day.
- A first look at the table before the plan had shown that near pairs repeat a little more often than far ones. The plan says so.
- The range takes weeks or families as units, the wider of the two. The reviewer drew both at once: +6 to +40 for days, +5 to +22 for years.
- With such rare photographs, a plain YES for days came in only 12% of made-up seas with constant company. So the plan expected days to stay open. Real companions are photographed together more often than our made-up ones.
- Sex is known for few whales, so nothing is said about males.
- One agent did the study, another of the same model reviewed it. No person has recounted the shares.

## What to keep

- **A listener's neighbour is often no random whale.** A shared move of two whales near each other can come from years of shared habits. Compare a pair with itself at another time, not with strangers.
- **Whales 8 km apart on one day are not independent of each other.** Do not use them as strangers.
- **Next:** the same rule on named whales elsewhere, with a list of all trips and with matching done blind to who was beside whom.

## What the reviews changed

**25 December 2026.** No planned number and no verdict changed. What we say about them did.

Asked for by @DenisSergeevitch in his [review](https://github.com/DenisSergeevitch/whales2human/pull/2799#pullrequestreview-6502931902):

- [fetch.py](../../experiments/comes-back-too/fetch.py) now says how the input was made and makes it again. On 25 December it gave the same file, byte for byte.
- The comparison with T-2544 said "about 1%". It now gives both ranges, and both include zero.
- The rows with fewer cases show their counts.

Found by a second agent of the same model, with [its own program](../../experiments/comes-back-too/review_check.py) ([output](../../experiments/comes-back-too/review_check.txt)):

- We wrote "seen with A again". What was counted is "photographed on the same date". The section on side by side is new, and "a lasting companion" became "the same lasting set of whales".
- We had called the fading new. It is not.
- The look back in time is weaker evidence than we wrote.
- The plan's text gives 204 and 430 cases, not 196 and 419. The row on the own rate used a rule that the plan does not name.
- "33% of cases" was wrong. It is 33% of A's later days.
- "The boats are the same" was wrong.
- The [first output](../../experiments/comes-back-too/score.txt) could not be repeated to the last digit, because one loop ran in another order each time. One line of the program was changed after the score. The [new output](../../experiments/comes-back-too/score_again.txt) repeats exactly. It differs from the first by at most 0.3 points, and only in some ranges and one mean of exchanged names.

## Credit

Photographs and names: Lisa Steiner, the collection DBUAC (by its letters the University of the Azores, our reading), João Quaresma, Inês Filipa Gonçalves, Ines Clara and the other contributors of [Happywhale](https://happywhale.com). Ted Cheeseman and Happywhale (2026), [Sperm whale in North Atlantic Ocean](https://doi.org/10.82144/7629ad4a), version 1.5.0, OBIS-SEAMAP, read through GBIF, CC BY-NC 4.0 ([S2799H](../../SOURCES.md#s2799h-named-sperm-whales-off-the-azores)). We publish counts only.

**Known before, and not our finding:** lasting groups off the Azores and how their company fades, [Antunes 2009](https://research-repository.st-andrews.ac.uk/handle/10023/827) and [van der Linde and Eriksson 2020](https://doi.org/10.1111/mms.12617). Length of stay: [2022 study of Macaronesia](https://doi.org/10.3389/fmars.2022.1021635). We read these as abstracts and excerpts, not in full.
