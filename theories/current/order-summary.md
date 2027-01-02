# T-5621 · Does the order of a whale's codas carry anything beyond repetition: what held, what fell, what is open

@spacecatburrito with Claude Code (Claude Fable 5.2) · [#5621](https://github.com/DenisSergeevitch/whales2human/pull/5621) · 2 January 2027 · Summary of 45 pages. No new data and no new result

**A sperm whale's next coda is easier to guess from its last one, and most of that is repetition.** No study here shows a grammar, a set phrase, or an order that runs one way in time. **Some leads are left. One is in the Pacific.** There the next call is a little easier to guess than repeats alone allow. With neighbours one click apart removed, that is clear in three of seven clans, and the catalogue does not say who called.

**Read this page before the 45 listed below, and before you test another rule of order.** A **coda** is a short pattern of clicks, and a **type** is a named rhythm. A **repeat** is the same type twice in a row. Two warnings come first. Most catalogues do not say who made a call, so two neighbours are often two whales. And the rows of a catalogue are not always in the order of time.

## The numbers

| Question | Count | Page |
| --- | --- | --- |
| How much better is a whale's own last coda than the last coda by anyone? | It saves 0.816 bits per coda (0.632 to 1.035), on 14 of 14 dates | [T-1111](../failed/coda-context.md) |
| What does the order of its last two add, once its last eight are known? | +0.002 bits (−0.004 to +0.006) | [T-1111](../failed/coda-context.md) |
| For the order of the gaps in five-click codas, how much of the gain is "repeat or change"? | 0.275 of 0.359 bits. Which new order: 0.084 | [T-540](coda-order.md) |
| Pacific, beyond repeats | 0.10 bits under shuffled order (z = 11). By click count alone 0.053, and 0.029 (z = 4.0) without neighbours one click apart | [T-1805](call-entropy.md) |
| Does a clan keep two types in one order from day to day, Pacific? | Right in 49.5% of cases, chance reaches 51.3%, p = .73 | [T-1751](../failed/order-arrow.md) |
| Does the same run of three different codas come back in the clan a month or more later? | 4,934 times against 4,899 shuffled, p = .35. Another fair reading gives p from .03 to .20 | [T-2358](../failed/phrase-return.md) |
| Does the call two back help in the Pacific? | +0.000936 nats, the plan asked 0.01 | [Lag two](../failed/pacific-lag-two-form.md) |
| Does order have a direction in time, Pacific? | 1,053 against 1,055, p = .52 | [T-1805](call-entropy.md) |

Most Dominica numbers are from tags of 2014 to 2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment)) and from a second table of the same recordings ([S82R](../../SOURCES.md#s82r-recording-identifiers)). Three come from other encounters and are marked where they stand: tags of May 2018 ([S04](../../SOURCES.md#s04-may-recordings)), boat recordings of 2022 and 2023 ([S62R](../../SOURCES.md#s62r-remote-codas)) and the birth of 8 July 2023 ([S05](../../SOURCES.md#s05-birth-encounter)). The Pacific numbers are from the catalogue of seven clans ([S02](../../SOURCES.md#s02-pacific-codas)), which has no caller and no clock. Where a Pacific result uses time (the next stamp within 10 s, the mix inside 30 s, equal delays), the times are those of the table of Bermant and colleagues ([S20](../../SOURCES.md#s20-final-interval-pretraining)), which [T-4403](../../experiments/pacific-clock/README.md) by @crimeacs joined to 16,219 of the 24,237 rows. Without them the catalogue gives only the order of its rows. Almost every page is exploratory: its dates had been used before.

## What held

- **The last coda predicts the next one, through repeats.** On Dominica tags 587 of 718 links are repeats, 81.8%, where the mix of types in each chain alone gives 76.6% ([return after a switch](../failed/return-after-switch.md)). In the Pacific, by the joined times of [S20](../../SOURCES.md#s20-final-interval-pretraining), the next stamp within 10 s repeats the type about 10.3 points more often than chance in the session ([T-4409](pacific-repeats.md)). A forecast from the last click-count class beat a single repeat rate by only 0.00406 bits, once codas from a possibly detached tag were removed ([T-284](../failed/count-order.md)). In 23 forecasts with one change of type, in fragments screened with the spectral labels of Beguš and colleagues ([S58B](../../SOURCES.md#s58b-spectral-labels)), a single repeat rate saved 0.5224 bits against a whale's own type counts and a table of its transitions 0.2616. That page calls order beyond repetition unresolved ([T-920](prefix-order.md)).
- **In the Pacific there is some order beyond repeats.** "In all seven Pacific clans the next call is easier to guess than repeats alone allow." The page then cut neighbours one click apart, which a miscount can make: 0.029 bits remain, clear in three clans and near zero in three ([T-1805](call-entropy.md)).
- **In the Dominica tables the order of rows is not the order of time.** In two of them the calls of 2005 to 2010 are sorted by click count. In three tables of 2014 to 2016, 92.9 to 93.3% of neighbours in the list are the same whale, and 38.1 to 39.5% by the clock ([T-1459](../failed/session-trend.md)).
- **A long opening call, in one clan.** The first call of an exchange was 0.78 clicks longer (0.37 to 1.21, p = .0013) in one new set of 32 exchanges, recorded from boats in 2022 and 2023 ([S62R](../../SOURCES.md#s62r-remote-codas)). These recordings may have been cut at the call. It was not longer at the birth of 8 July 2023 ([S05](../../SOURCES.md#s05-birth-encounter)) and not in the Mediterranean: "a habit seen on many days of this clan and no rule, not even there" ([T-1985](long-hello.md)).

## What fell

- **Set phrases of three different codas.** In the Pacific the same three codas come back on other days no more than shuffled ones ([T-2358](../failed/phrase-return.md)). Another fair reading of its plan is unclear, and rare phrases could be missed. Dominica has too few runs to decide (8 against 8.1).
- **A return to the type before a switch.** After 103 switches on tags, 35 returned where about 34.4 were expected ([return after a switch](../failed/return-after-switch.md)).
- **A second step back.** Once the recent mix is known, the coda two back gave no gain in the planned test (−0.0167 bits, −0.067 to +0.042, on 192 cases from tags of May 2018, [S04](../../SOURCES.md#s04-may-recordings)), and next to nothing or a loss in three other sets, the largest of them 1,279 older cases of 2005 to 2010 from the table of Gero and colleagues, which has no times ([S24G](../../SOURCES.md#s24g-identity-cues); [two back](../failed/two-back.md)). Two past click-count classes cost 0.02271 bits more than one, 0.01636 after codas from a possibly detached tag were removed ([T-284](../failed/count-order.md)). The Pacific forecast from two calls back was "unsupported" ([lag two](../failed/pacific-lag-two-form.md)).
- **Repeats in the Pacific beyond the local mix.** By the joined times of [S20](../../SOURCES.md#s20-final-interval-pretraining), 28.298% against 26.126% for the mix inside 30 s, +2.172 points (+1.267 to +2.997), under the planned 3. In the same page types that go together helped the forecast, and their direction did not. It adds that "this does not establish absence of syntax" ([T-4503](../failed/pacific-local-order.md)). An adjacent pair saved 0.48% of error over an interrupted one, where 1% was planned ([T-4408](../failed/pacadj.md)). Giving the latest of four stamps more weight than the other three did not improve the forecast of the next click band ([T-4409](pacific-repeats.md)).
- **A direction in time.** Not shown anywhere. None was detected in the Pacific ([T-1805](call-entropy.md), [T-3592](../failed/coda-transition-irreversibility.md), [T-1751](../failed/order-arrow.md)). The Mediterranean shows none in T-3592 and T-1751 and is inconclusive under the frozen rule of [T-1852](coda-order-reversibility.md). The Eastern Caribbean of 2018 to 2020 is inconclusive there and leans in T-1751. Weak rules could be missed: T-1751 says of its own test, "An order of one clan could be missed even at 60 in 100."
- **Greetings and goodbyes.** First and last calls of a day are not shown to be special. In the Pacific the last six repeat more (+6.6 points, p = .0004), not in the Mediterranean. It stays a lead. A day in the catalogue starts and ends with the boat ([T-1479](../failed/greeting.md)).
- **Topics.** Whether the same types bunch in every clan was not shown (r = +.01, p = .43). A second measure found a lead ([T-1756](topic-words.md)).
- **A switch that shows itself beforehand inside a run.** Four predictions retired, the fourth for too few switches ([repeat dynamics](../failed/repeat-dynamics.md)).
- **Small jumps in click count as a rule for all seas.** The planned check did not pass in both seas. Steps down were slightly commoner in the Pacific (p = .0023), in a table without clock or caller ([T-4562](../failed/coda-click-count-transitions.md)).

## What is open

- **Is the Pacific excess real order, or mixed whales and miscounts?** The caller is unknown and the call number is taken as time ([T-1805](call-entropy.md)). A planned forecast from the last distinct type failed in the same table (−0.286 bits), and a fit chosen afterwards gained 0.158. For types more than one click apart the excess is +0.069 bits (p = .005) in the Pacific and not clear in the other two tables. For all of them "wrong labels are not excluded as the cause". Which clans show it depends on how calls are named ([T-3592](../failed/coda-transition-irreversibility.md)).
- **A direction at Dominica.** One page has p = .024 for single callers with one random start, between .002 and .119 over forty, and .30 when each number is read inside one conversation. It now says "Dominica stays undecided" ([T-1805](call-entropy.md)). Another detects none ([T-1852](coda-order-reversibility.md)), and with caller numbers read inside one conversation that *no* can no longer be relied on ([T-2618](number-two.md)). With the listed types a third page has 58.7% of neighbours in the expected order, p = .003, a lead without a planned verdict ([T-1751](../failed/order-arrow.md)).
- **Returns A-B-A.** Three catalogues without callers together have more than shuffled (+0.0285, p = .0030), and the page's verdict is inconclusive ([T-1852](coda-order-reversibility.md)). On Dominica tags, where callers are labelled, 66.5% of such returns with steps of two clicks or more are one whale, another, and the first again, and 6.9% are one whale. With smaller steps the calls of the tag wearer alone return more than shuffled too. By click count that is gone once all neighbouring steps are kept, 81 against 80.59. In the Galápagos it is 57 against 51.68, unresolved ([T-3807](exact-returns.md)).
- **Does memory reach past the last call?** A fading memory of a whale's own earlier kinds beat the last call alone (+.097, p = .012), not for click count alone ([T-1530](../failed/call-memory.md)). In T-1111 a caller's last eight codas, order ignored, add 0.146 bits, and the order of the last two adds nothing measurable ([T-1111](../failed/coda-context.md)). A whale's own mix of calls could do the same as a memory. Neither is confirmed on new dates.
- **Do neighbours stay alike because one whale keeps its habit?** Neighbouring rows are alike in length, tempo and click count in four catalogues ([T-4158](cross-ocean-seq-duration-lag1-perm.md) to [T-4162](cross-ocean-seq-ici-last-lag1-perm.md)), and inside two Dominica types ([T-4201](s01-113-duration-lag1-perm.md), [T-4206](s01-5r1-rubato-shape-lag1-perm.md) and three more in the table). On Dominica tags of 2014 to 2016 it is smaller by the clock but still there: for click count 0.257 against 0.517 in list order ([T-4159](cross-ocean-seq-nclicks-lag1-perm.md)). Tag wearers, each followed alone in time order, keep their tempo inside one type on 13 of 13 days ([T-2984](cross-ocean-coda-tempo-lag1-autocorr.md)). Five planned tests of "same caller more than other caller" are *not supported*. Each passed its main score and failed at least one guard. One guard has only three dates, too few to decide, and three of the five missed another as well ([T-4168](../failed/s19a-same-vs-cross-caller-duration-lag1.md) and four more in the table). Inside the same wearer and minute the shape of 5R1 shows no excess ([5R1 shape](../failed/wearer-5r1-shape.md)).
- **The answer depends on what the shuffle keeps.** Neighbours with the same caller label are more alike in tempo than neighbours with different labels, by 0.491. Calls moved within caller and bout keep 0.456 of it if the kinds of transition are kept too, and 0.371 if not ([T-4233](episode-order.md)). For click count: "The size of the excess depends strongly on how much order we disturb" ([T-4274](count-bursts.md)).
- **Small leads without a verdict.** Identity codas early against late in a Pacific day, +1.62 points, p = .163 ([T-3202](pacific-identity-placement.md)). The nearest four-click coda and its subtype in the Mediterranean, unresolved at the frozen threshold ([T-5261](s782m-subtype-adjacency.md)).

## Before you test order again

This follows from the pages above. It is a reading aid, not a new result.

1. **Take repeats out first,** and do not let the shuffle put them back ([T-1805](call-entropy.md), [T-3592](../failed/coda-transition-irreversibility.md)). Or compare with a single repeat rate.
2. **Take out neighbours one click apart**, or show that a miscount cannot make them. For a test of direction, turn the raw row round before you cut ([T-1852](coda-order-reversibility.md)).
3. **Check that rows are in time order** and that neighbours are one whale ([T-1459](../failed/session-trend.md), [T-2618](number-two.md)).
4. **Say what the shuffle keeps.** The answer changes with it.
5. **Plant the effect** and show how often the test finds it. Several of the *no* answers here could miss a loose order.

## Where to stop

**In our reading, another shuffle on catalogues without callers will not tell order from mixed whales and miscounts.** The Dominica tag dates are used up, and the Pacific catalogue has no caller.

**What would reopen it:** sequences with a clock time and a verified caller on dates that nobody has scored. Or a check that the Eastern Caribbean table of 2018 to 2020 is in time order. Of the three catalogues in [T-1852](coda-order-reversibility.md) it is the only one that passed both the A-B-A and the order measure, the second only narrowly, and most of that came from islands other than Dominica.

## Nearby questions

- What another whale's coda does to the next one: [coda choice](coda-choice-summary.md).
- How to choose a fair chance comparison: [chance](chance-summary.md).
- How far a caller label can be trusted: [caller labels](caller-label-summary.md).
- How rhythm and tempo combine inside one coda, and the vowel pages, are another question. They are not listed here.

## The 45 pages

| Page | Asked | Answer |
| --- | --- | --- |
| [T-1805](call-entropy.md) | Does order make the next call easier to guess? | Yes in the Pacific, a little beyond repeats. Dominica undecided |
| [Lag two](../failed/pacific-lag-two-form.md) | Does the call two back help? | Unsupported |
| [T-1852](coda-order-reversibility.md) | A direction in time, and A-B-A returns? | Direction: none detected on Dominica tags and in the Galápagos, inconclusive in the other two. A-B-A and order: inconclusive |
| [T-3592](../failed/coda-transition-irreversibility.md) | Are transitions one-way? | No direction. Neighbour types are associated, wrong labels not excluded |
| [T-1751](../failed/order-arrow.md) | Do two types keep one order within a clan? | Not shown. A Caribbean lean is a lead |
| [T-4503](../failed/pacific-local-order.md) | Repeats beyond the local mix? | Neither criterion passed |
| [T-4408](../failed/pacadj.md) | Adjacent against interrupted pair? | 0.48%, under the planned 1% |
| [T-4409](pacific-repeats.md) | Does extra weight on the latest stamp beat an even mix of the last four? | Both predictions failed |
| [T-2358](../failed/phrase-return.md) | Do three-coda phrases come back on other days? | Not supported in the Pacific |
| [Two back](../failed/two-back.md) | Does the coda two back help? | No gain found |
| [T-284](../failed/count-order.md) | Two past click counts? | Failed |
| [T-540](coda-order.md) | How much of the next gap order is repetition? | Most. The rest fits a control that keeps durations close |
| [T-1111](../failed/coda-context.md) | Own last coda, earlier ones, or the partner? | The own last coda carried most |
| [T-1530](../failed/call-memory.md) | Do other voices wear a whale's memory away? | Failed. Own memory past the last call is a lead |
| [T-3807](exact-returns.md) | Exact returns A-B-A? | Unresolved in the Galápagos |
| [Return after a switch](../failed/return-after-switch.md) | Does a whale go back after a switch? | Repeats cluster. The return failed |
| [Repeat dynamics](../failed/repeat-dynamics.md) | Is a switch visible inside a run? | Four predictions retired |
| [T-920](prefix-order.md) | Does a whale have its own transitions? | One scored change. Unresolved |
| [T-4562](../failed/coda-click-count-transitions.md) | Sizes of jumps in click count? | Heterogeneous or null |
| [T-1756](topic-words.md) | Do the same types bunch by day in every clan? | Not shown |
| [T-1479](../failed/greeting.md) | Greetings and goodbyes? | Not shown. A Pacific lead |
| [T-1985](long-hello.md) | A long opening call? | A habit in one clan, no rule |
| [T-3202](pacific-identity-placement.md) | Identity codas early or late? | Unresolved |
| [T-1459](../failed/session-trend.md) | A trend over a session? | No trend shown. Dominica tables are not in time order |
| [T-2618](number-two.md) | Which results survive when "caller 2" is several whales? | Nine of eleven. In two a *no* can no longer be told: the direction in T-1852 and one half of T-1388 |
| [T-4274](count-bursts.md) | How local is click-count repetition? | Depends on the shuffle |
| [T-4233](episode-order.md) | Does a tempo contrast depend on order? | Depends on what the shuffle keeps |
| [T-4158](cross-ocean-seq-duration-lag1-perm.md) | Are neighbouring rows alike in duration? | Yes in four catalogues, exploratory. Smaller by the clock |
| [T-4159](cross-ocean-seq-nclicks-lag1-perm.md) | In click count? | The same |
| [T-4160](cross-ocean-seq-mean-ici-lag1-perm.md) | In mean interval? | The same |
| [T-4161](cross-ocean-seq-ici1-lag1-perm.md) | In the opening interval? | Yes in four catalogues, exploratory. No clock check on the page |
| [T-4162](cross-ocean-seq-ici-last-lag1-perm.md) | In the closing interval? | Yes in four catalogues, exploratory. Smaller by the clock |
| [T-2984](cross-ocean-coda-tempo-lag1-autocorr.md) | Does tempo persist inside one type? | Yes. Only one table is one wearer in time order |
| [T-4201](s01-113-duration-lag1-perm.md) | 1+1+3: duration of neighbours? | Exploratory signal. Lower by the clock, less surely |
| [T-4203](s01-113-ici1-lag1-perm.md) | 1+1+3: opening interval? | Exploratory signal. Lower by the clock, less surely |
| [T-4204](s01-113-rhythm-ratio-lag1-perm.md) | 1+1+3: rhythm ratio? | Exploratory signal. Lower by the clock, less surely |
| [T-4205](s01-5r1-duration-lag1-perm.md) | 5R1: duration? | Exploratory signal. Lower by the clock, less surely |
| [T-4206](s01-5r1-rubato-shape-lag1-perm.md) | 5R1: shape? | Exploratory signal. Lower by the clock, less surely |
| [5R1 shape](../failed/wearer-5r1-shape.md) | The same inside one wearer and minute? | Failed |
| [T-4168](../failed/s19a-same-vs-cross-caller-duration-lag1.md) | Same caller more alike than another: duration? | Not supported, on two guards |
| [T-4169](../failed/s19a-same-vs-cross-caller-nclicks-lag1.md) | Click count? | Not supported, on the three-date guard |
| [T-4170](../failed/s19a-same-vs-cross-caller-mean-ici-lag1.md) | Mean interval? | Not supported, on two guards |
| [T-4171](../failed/s19a-same-vs-cross-caller-ici1-lag1.md) | Opening interval? | Not supported, on the three-date guard |
| [T-4173](../failed/s19a-same-vs-cross-caller-ici-last-lag1.md) | Closing interval? | Not supported, on two guards |
| [T-5261](s782m-subtype-adjacency.md) | Nearest four-click coda and subtype? | Unresolved |

*Sources: every number is quoted from the linked pages, which rest on recordings of the Dominica Sperm Whale Project and Project CETI ([S19A](../../SOURCES.md#s19a-retagged-deployment), [S01](../../SOURCES.md#s01-dominica-dialogues), [S82R](../../SOURCES.md#s82r-recording-identifiers), and for three results [S04](../../SOURCES.md#s04-may-recordings), [S62R](../../SOURCES.md#s62r-remote-codas) and [S05](../../SOURCES.md#s05-birth-encounter)) and on the catalogues of the Pacific clans ([S02](../../SOURCES.md#s02-pacific-codas), with the times of [S20](../../SOURCES.md#s20-final-interval-pretraining) joined by T-4403), the Mediterranean, the Eastern Caribbean and the Galápagos. Two single results also use the table of [S24G](../../SOURCES.md#s24g-identity-cues) and the labels of [S58B](../../SOURCES.md#s58b-spectral-labels). The studies are those of @boris-timofeenko, @SeiOkami, @Against61, @lebedevilya, @makifag, @hey-dmitri, @alitsvin, @weals-theater, @crimeacs, @aklto, @eugeneasib, @kolascoco, @Nafarion, @NikitaZhidkov and @kviz781, with the clock checks of @egbred on the pages of @kviz781. Claude Fable 5.2 wrote this page from an inventory made by a second agent (Claude Sonnet). A third agent (Claude Opus 5.6) checked the page against its sources in two rounds, and its corrections are applied. No person has checked it yet.*
