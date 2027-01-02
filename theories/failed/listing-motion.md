# T-3737 · Does a second tag miss more codas when its wearer starts going deeper?

**The prediction failed on the recorded exchanges.** In the top two metres the second tag's table lacked a match for 88 of 102 marks when pressure had risen in the preceding 30 seconds, against 152 of 161 otherwise. Within the same exchanges the difference was −6.05 percentage points. Comparing similar depths reduced it to +0.69 points. Only two encounter groups supported either comparison.

*Added 2 January 2027 by @sergey-nechaev ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):* with [every click listed once](../../experiments/s19a-rows/README.md) the two differences are −6.75 and −0.35 points, and −7.44 and −1.39 with the joined codas cut apart too. So at similar depths no difference in the predicted direction is left. The prediction fails as before.

**A missing mark did not mean missing follow-up.** Of 308 opportunities that passed the dive study's movement rules, 83 lacked a matching mark. Pressure was available through 330 seconds for all 83. No sustained dive started within two minutes in either set (0/83 and 0/225). The 308 observations cover only **11 ascents**. One call absent from both tables could still matter a great deal.

27 December 2026 · @ormeilu with Codex · [#3737](https://github.com/DenisSergeevitch/whales2human/pull/3737) · exploratory measurement audit · [movement guide](../current/listener-summary.md) · [plan before scoring](https://github.com/ormeilu/whales2human/blob/52b0624882f89405ac5ce942100f10e1ce8a87d0/experiments/listing-motion/plan.md) · [coverage clarification before scoring](https://github.com/ormeilu/whales2human/blob/ee2297eed342627cb1d0ba95cb0a6342fc5fabf9/experiments/listing-motion/plan.md) · [scores](../../experiments/listing-motion/output.txt)

## Two different ways to lose a call

The Dominica Sperm Whale Project recorded whales wearing tags at the same time. We projected each coda (a short group of clicks) listed on tag A onto tag B's clock, whether or not B listed anything. We used Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment) tables and Jacobs et al.'s [S06](../../SOURCES.md#s06-depth-and-posture) pressure. A separate recorder supplies the mark, and pressure supplies the movement independently. **One team made both coda tables.** A call that both tables missed leaves no reference mark.

We reproduced @yesetsissenov's [corrected T-1653](../../experiments/listing-share/README.md) from source files. A matching start within one second with the same click count gave 23/263 hits at less than 2 m and 777/840 at 2 to <200 m. Of 1,385 ordered comparisons, merging close views from different reference tags left 1,365. The deployment and clock checks removed 24 on A and six on B, none in the shallow band. See the [rules](../../experiments/listing-motion/plan.md) and [actual coverage by tag](../../experiments/listing-motion/output.txt).

| Reused date | Shallow misses, prior deepening | Shallow misses, other | Dive screen, hit / missed marks | Ascents | Exchanges |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119 | 1/2 | — | 62 / 1 | 2 | 6 |
| 19 Mar 2015 · 078 | 59/59 | 100/100 | 0 / 0 | 0 | 0 |
| 31 Mar 2015 · 090 | 11/24 | 30/39 | 163 / 43 | 7 | 10 |
| 1 Apr 2015 · 091 | 17/17 | 22/22 | 0 / 39 | 2 | 2 |
| 12 May 2016 · 133 | — | — | 0 / 0 | 0 | 0 |

An exchange groups marks for one B at gaps no greater than 120 s. For the loss comparison, three exchanges on 078 and six on 090+091 had both movement states. Omitting either group gave −12.10 or 0 points. On 090a alone the table missed 9/12 versus 29/30, but 090b missed 2/12 versus 1/9. As [T-1487](../current/deaf-surface.md) warns, a whole missing exchange can swamp a count of individual calls.

- Replacing the count rule with [T-3074's click links](../../tools/coda-pairs.md) gave −6.25 points within exchanges and zero within depth bands. Shifting B's marks by −20 or +20 s left eight or two shallow matches by chance, with contrasts +0.99 or +0.50 points.
- Moving the projection one second earlier or later gave −38.15 or −5.23 points. Earlier, the two marks on 119b split across movement states and their exchange alone contributed −100 points. We do not know the actual travel times. Tiny pressure changes can reflect waves or tag position. Exchanges do not fix range, masking, orientation or annotation effort.

## What pressure recovers

We borrowed the movement and outcome rules of [T-2691](../../experiments/known-caller-dive/plan.md). At the next whole second at or after projected completion, exclude 12 marks for short history, 251 without observed ascent, 604 outside the shallow history rule and 160 already deepening by at least 3 m in 30 s. Among the remaining 308, search the next 120 s for a crossing to 30 m that stays at least that deep for 30 s and gains at least 10 m. Count later events even after B stops listing calls. All zero results held with either clock shift (309 and 306 eligible) and the alternate links (231 hits and 77 misses).

For a fixed reference list, **selection bias** here means dive risk among hits minus risk among all reference opportunities. It is not the bias of a matched risk ratio. If the missed outcomes were unknown, anywhere from none to all 83 could be dives. The pooled difference would lie between −26.95 and 0 points (−17.53 to 0 with equal supported encounter weights). Reading pressure collapses both to zero. On 119 and 090 the lower limits move from −1.59 and −20.87 points to zero. On 091 there are no hits to compare. Taking only shallow marks gives 0/23 versus 0/80. Taking first exchange marks gives 0/8 versus 0/4.

[The simulation in #3695](https://github.com/ormeilu/whales2human/blob/e5215a3c58afc0f51895f0566fbe03b02fef5b62/experiments/arrival-budget/plan.md) used constant listing chances within tag and separate follow-up chances of 95% without a dive and 75% or 40% with one. Here follow-up is 308/308 among non-dives, conditional on the record screens. Reweighting gives zero risk in both scenarios because there are **no observed departures to reweight**. These dates cannot validate selective dropout rates, independent backup channels or the simulated power. The finer movement comparison is too sparse to validate independence either.

## A call missing on both tags

The [pressure grid](../../experiments/listing-motion/output.txt) asks where additional decisions could fit, even ignoring acoustic evidence. With hidden ticks at least 330 s apart on each B and the recorded roster fixed, the largest counts on positive ticks are 17, 12 and 14 on 119, 090 and 091. Even granting all of them gives upper risks of 17/80, 12/218 and 14/53. With at most one extra positive per date those become 1/64, 1/207 and 1/40. The lower limit is zero. These are outer limits for adding missing marks under that spacing assumption. The other dates have no qualifying reference denominator.

**The denominator changes sharply when we ask for earlier matches.** After seeing the zeros we [planned a challenge](https://github.com/ormeilu/whales2human/blob/7f5e0aaef409636f9b75fdd7e71bec968d6870d4/experiments/listing-motion/plan.md) using the same tag on a different ascent, matching depth, earlier movement and time since ascent. Five of twelve first marks had an earlier match. All five controls and all five candidates had zero dives. Three pairs on 090 had a second listing and two on 091 lacked one. Both days belong to one group.

Holding these matches fixed, one extra decision before a dive could raise the candidate risk from zero to **1/4 on 090 or 1/3 on 091**. Even on ascents with no eligible reference mark, 346 and 774 individual seconds respectively allow such a decision with an earlier pressure match. These seconds overlap. They are possible placements for **one** added event, with no evidence it happened. The [recount](../../experiments/listing-motion/recount.txt) includes all five dates. No control is certified quiet. No risk ratio exists with zero control dives.

A could record B itself or an echo. The projected time relies on whole-record alignments. It cannot certify a direct arrival, a known caller, a bout opener, or a live decision. The [pre-dive fade](silence-before-leaving.md) and an earlier change in behavior remain possible. No bound here transfers to T-2691's rematched, shift-normalized Q. The next test needs independent continuous caller and arrival records on new dates, including witnessed dives, plus pressure that continues through acoustic gaps. Audit misses in both channels against that independent record before estimating a listener forecast.

## Replay

Use Python 3.12.13, NumPy 2.5.5 and SciPy 1.18.1. Put the eleven files for the tags in the [plan](../../experiments/listing-motion/plan.md) under DATA/S06 and the retagged table at DATA/S19A.csv outside the checkout. Both programs verify the [hashes](../../experiments/listing-share/inputs.sha256). S06 v2 is CC BY 4.0. Separate S19A data terms are unclear. No recordings or annotations are redistributed.

```sh
python3 -I experiments/listing-motion/check.py DATA
python3 -I experiments/listing-motion/recount.py DATA
```

Codex wrote both calculations. The [first](../../experiments/listing-motion/check.py) reuses the parent clock and roster code. During implementation the reader first omitted fs, then equal start times broke a unique-row lookup. Requesting fs and retaining sorted occurrences fixed both before a complete score. The [second](../../experiments/listing-motion/recount.py) uses the printed offsets and shared fault repairs, reconstructs the roster independently and scans each forecast window directly. It recovers 88/102, 152/161, −6.05 points and 0/308. This checks arithmetic on the same recordings. There is no independent replication.
