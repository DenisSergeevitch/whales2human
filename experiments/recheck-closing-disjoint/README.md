# W01 · Pacific pairs without reuse, checked again: reproduced; a recent-tempo check has too little room to decide

**Verdict.** By the plan it **survives**: each of the three planned attempts
left a positive minimum. The attempt that matters most is too thin to decide,
and what it shows leans towards the rival. Peers that must also match the gap
just before the trigger (B1) exist for only 64 of the 129 Pacific forecasts.
In 60 of those 64 every such peer ends within two clicks too, so at most three
forecasts could score an extra hit. The minimum there is +1, and it is 0 or −1
under several post hoc removals. The rival "counting plus recent tempo" is **not excluded** in
the Pacific, and it is **not shown to explain** the advantage either.

Re-check of [closing-disjoint](../../discoveries/closing-disjoint.md)
(#2656, @d0kukin, merged 24 December 2026) · owner @aklto with Claude Code
(Opus 5.5; corrections by Opus 5.6) · 25 December 2026, corrected
26 December 2026 · **exploratory**: a reproduction and sensitivity analysis
on spent annotations, no new encounters.

[Plan](plan.md) (committed before the program, which was committed before
its output; the commit order cannot prove when code first ran) ·
[program](recheck.py) · [score](score.txt) · after the score:
[checks](after.py), [output](after.txt) · [second recount](check2.py),
[output](check2.txt) · [follow-up of 26 December](followup.py),
[output](followup.txt)

## Which earlier studies asked this?

- **[#2656](../../discoveries/closing-disjoint.md)** is the study repeated
  here: S02, 129 matched forecasts on 28 dates from 1985 to 2014, each coda
  used once.
- **[#1591](../../theories/current/w01-rhythm-template.md)** (@aklto, merged)
  already asked B1's question on the same S02 rows: does the slowdown add
  anything beyond the rhythm before it? It scored 279 of the 285 forecasts
  in 12 years. Its peers came from **other years** and were matched on
  **all** gaps before the trigger. Result 263/279 against 242.90, with an
  interval that includes zero. Most of the excess sat where no close
  neighbour existed, and the closest third barely tested the slowdown. B1
  takes peers from the **same date**, matches **one** gap on top of #2656's
  rules and uses each row once. It meets the same obstacle.
- **[T-1177](../../theories/failed/w01-count-clock.md)** (#1177) and
  **[T-1942](../../theories/current/w01-previous-template.md)** (#1942), both
  @aklto and merged, tested W01's trigger against fitted models of click
  number, elapsed time and tempo on the 354 eligible S02 codas (56 dates).
  Neither found a stable gain from the trigger.

*Added 26 December 2026.* The [plan](plan.md) names T-1177 only in passing
and does not mention #1591 or #1942. Its section "What I already know"
should have said that the same owner had tested W01 against tempo on these
rows. B1 is therefore a re-check, not a first test. The plan is left as
committed.

## What was checked

#2656 says that when each Pacific coda may be used only once, as forecast
or as peer, the W01 slowdown side keeps a strictly positive minimum of
extra endings within two clicks over its counting peers. I wrote the
calculation again and tried three ways to break the claim. The rules come
from the #2656 plan and from reading [closing.py](../closing.py) (lines
37–60 and 84–160) and the
[overlap audit](../../theories/failed/overlap-audit.md). The S05 rules of B3
are not in the #2656 plan at all. No code of #2656 or W01 was imported or
run. My opening screen and peer search follow the order of closing.py, so an
error in reading its rules would be shared.

## Result

**Reproduction.** These numbers of #2656 come back:

- 24,237 rows, 2,069 reaching nine clicks, 354 eligible on 56 dates, 285
  forecasts, 268 hits, 129 matched forecasts, 123 hits against 105.17;
- 71 disjoint pairs, **+6 to +10**, and every line of the date table;
- without Galápagos 2013 49 pairs, +4 to +8; without Ogasawara 2007–08 63
  pairs, +3 to +4; without both 41 pairs, +1 to +2; removing any one date
  leaves +5 to +7;
- with every eligible peer 79 pairs, +6 to +13; 53 pairs, +5 to +10; 71
  pairs, +3 to +6; and 45 pairs, +2 to +3 (same order);
- 65 as the largest set that can tie, and +7 to +10 and +5 to +8 (without
  Galápagos 2013) when every comparison uses exact decimals.

The first three programs left out the row and date counts, two of the four
every-peer lines, the 65 and the exact decimals. The
[follow-up](followup.txt) added them.

The R and B1 bounds were solved twice (a two-step and a weighted integer
program) and by brute force on dates with up to 22 candidate pairs. B2 and
B3 used the two-step program only in the score. The [second
recount](check2.py), with its own loader and peer search, covers R (all, and
without both efforts), B1, B2 and B3 with withholding. It does not cover each
effort alone, the every-peer lines or S05 without withholding. The
exact-decimal part of the follow-up reads S02 a third time and gives the same
pair counts for each effort and every-peer line. All four programs come from
the same owner's agents.

| Attempt to break it (planned) | Matched forecasts | Disjoint pairs | Extra hits, min to max | Breaks? |
| --- | ---: | ---: | ---: | --- |
| **B1** peers must also match the gap just before the trigger within 10 ms | 62/64 vs 60.33, 19 dates | 41 | **+1 to +2** | no |
| **B2** leave out one location, rematch (8 locations) | | 40 to 70 | lowest **+3 to +4** (without JPN_Og), without GAL +4 to +7 | no |
| **B3** S05 birth encounter, shared-time rows withheld | 69/73 vs 38.83, 1 date | 27 | **+4 to +12** | no |

By the plan the claim **survives**. The plan declared these "not a vote"
before the score: B1 without both field efforts gives **+0 to +1** in 26
pairs, a tie that would have broken the claim had it voted. S05 without
withholding gives +7 to +12, S05 with the B1 rival +4 to +9, and S05 with
every peer +3 to +26.

B2 alone could hardly break the claim: its weakest case, without JPN_Og,
is the same as #2656's own check. B3 is one encounter from the data that
chose W01's allowance. B1 is the only attempt that brings in a new rival.

## What B1 can and cannot show (post hoc, 26 December)

B1 changes two things at once: which forecasts are left and which peers they
get. On the same forecasts ([output](followup.txt)):

| S02 forecasts | Peers | Hits | Expected | Advantage | Disjoint pairs |
| --- | --- | ---: | ---: | ---: | --- |
| All 129 | W01 | 123 | 105.17 | 17.83 | 71, +6 to +10 |
| The 64 that B1 keeps | W01 | 62 | 57.33 | 4.67 | 46, +3 to +4 |
| The same 64 | B1 | 62 | 60.33 | 1.67 | 41, +1 to +2 |
| The 65 without a B1 peer | W01 | 61 | 47.83 | 13.17 | 40, +4 to +7 |

- **Most of the drop is lost coverage.** Of the 16.17 lost, 13.17 (81%)
  leaves with 65 forecasts that have no B1 peer. Changing the peers on the
  other 64 takes 3.00.
- **Those 65 are not neutral about tempo.** In 102 of their 109 pairs the
  forecast's gap before the trigger is more than 10 ms longer than that of its
  W01 peer (median 22 ms). The forecast was already the slower call before the
  trigger, which is the difference B1 was meant to remove. The 13.17 has not
  been tested against recent tempo.
- **On the 64 that remain, the tempo match takes most of the advantage:** 3.00
  of 4.67. Forecasts with a peer that misses fall from 13 to 4. Among all their
  eligible peers, those within 10 ms end within two clicks in 124 of 131 cases,
  the others in 90 of 106 (rows are reused, so this only describes). The whole
  3.00 comes from two dates of one field effort, 11 and 15 February 2013 in the
  Galápagos.
- **The dates that carried #2656 are mostly gone.** Ogasawara 2007–08 keeps 1
  of 11 matched forecasts, Galápagos 2013 keeps 22 of 44. Of the seven dates
  with a positive minimum, four have no B1 peer (2007-02-09, 2007-10-11,
  2008-09-20, 2008-09-23). The one losing date, 2013-04-10, has none either.
- **There is almost no room left.** In 60 of the 64 forecasts every B1 peer
  also ends within two clicks. Only rows 4600, 8056, 19341 and 20482 have a
  peer that does not, and 20482 misses as well. So at most three forecasts
  can score +1. With W01's peers 30 of 129 could. Only 6 of the 64 have 12 or
  more clicks and could miss at all. That ceiling comes from
  [#93](https://github.com/DenisSergeevitch/whales2human/pull/93), and
  [T-184](../../discoveries/closing-ceiling.md) split these 129 rows by it:
  105/105 against 89.83 up to 11 clicks, 18/24 against 15.33 from 12.
- **S05 leaves more room.** All 36 forecasts there could miss, and 12 could
  score +1. The same 36 go from 23.17 expected with W01's peers to 28.50 with
  B1's, against 35 hits. The minimum stays +4 in 23 pairs. But this is one
  encounter from data that chose W01's allowance, and it was planned as "not
  a vote".

## How thin B1 is (chosen after the score)

- **One pair decides the minimum.** The +1 comes from two single forecasts on
  Galápagos dates, row 4600 (1985-04-16, a nine-click coda whose last gap
  is the trigger) and row 8056 (2013-02-16), against one loss, row 19916
  (2013-05-22). Removing one date takes the minimum to **0**. This was found
  right after the score, before any review.
- **Leaving out one location** under the B1 peers gives +1 to +3 for seven
  locations. **Without GAL it gives −1 to −1** in 20 pairs: 33/35 against
  34.00 ([output](check2.txt), added after the first review).
- **The limit matters.** The minimum is −1 at 4 and 5 ms, 0 at 6 ms, +1 from
  7 to 10 ms, +3 at 15 ms, +7 at 20 ms and +6 at 30 ms. Stricter limits also
  shrink the sample (27 pairs at 5 ms).
- **Rounding.** Exact decimals in every comparison add two forecasts, rows
  20401 and 21034: 63/66 against 61.33, 43 pairs, still +1 to +2. Both are from
  Ogasawara, which then keeps 3 of 11, and three instead of four of the
  positive dates have no B1 peer. The same 66 give 57.67 with W01's peers. At
  most three can still score +1. Exact decimals in the new gap condition alone
  add one ([output](after.txt)).

## Corrections · 26 December 2026

After an independent review of this branch. The planned score and the verdict
are unchanged.

- *Replaced: "**Most of the advantage goes.** Peers that also match the last
  gap end within two clicks in 60.33 of 64 cases [...] With the nearest three
  of all peers the expectation was 105.17 of 129" and "Why matched recent pace
  absorbs most of the advantage is not tested here."* The two figures belong
  to different sets of forecasts. See the table above.
- *Replaced: "After review it is **qualified** (post hoc)."* The plan uses
  "qualified" for a planned attempt that breaks, and none did. The post hoc
  results make B1 fragile. They do not qualify the finding.
- *Replaced: "So **B1 is the only informative attempt.**"* It is the only one
  with a new rival, and it is too thin to decide.
- *Replaced after a second review the same day: "weak evidence in both
  directions".* That left out the two tempo facts above, which lean towards
  the rival.
- *Replaced: "Every number of #2656 comes back" and "matched every number"*,
  by the lists of what each program computed.
- *Replaced: "I rewrote the whole calculation from the plan text."* I had also
  read closing.py, as the plan says.
- *Replaced: "Exact decimals instead of floats add one forecast."* That run
  used them in the new gap condition only.

## Progress bar

Stage PATTERN, check **settled**: not passed. Every collection here was
used for W01 and S05 was among the data that chose the two-click
allowance, so nothing here is held out. The bar stays at PATTERN 3. A
pass would need a positive disjoint minimum against counting and
recent-tempo peers on independent encounters, with enough peers that go on.

## Limits

- Same annotations as #2656 and W01; a reproduction, not a replication.
- B3 is one encounter. Its minimum is a selection bound inside one date,
  not a test over encounters.
- B1's 10 ms limit was copied from the pace rule, not tuned.
- No caller identity: peers and forecasts may come from different whales.
- **Disjoint rows are not independent events.** Pairs on one date come from
  one encounter, with up to 12 pairs on 2000-08-05. S02 has no tag column.
  The bounds are selection ranges, not trial counts.
- **One coda may be listed twice.** Rows 19537 and 19539 (2000-08-05) agree
  within 0.03 ms at every gap, as [#1591](../../theories/current/w01-rhythm-template.md)
  noted. Leaving out either or both keeps 71 pairs, +6 to +10, and for B1 41
  pairs, +1 to +2.
- The 37 S02 rows on uncertain dates (rows 21927–21962 and 19264, from
  [#2656's plan](../pacific-disjoint-plan.md)) are only checked, not
  excluded. None of them is eligible.

## Command

```sh
D="$HOME/whales2human-inputs"
E=experiments/recheck-closing-disjoint
set -- "$D/S02/pacific_coda_data.csv" "$D/S05/Haifa_annotations.csv"
python3 -I $E/recheck.py "$@"    # = score.txt
python3 -I $E/after.py "$@"      # = after.txt
python3 -I $E/check2.py "$@"     # = check2.txt
python3 -I $E/followup.py "$@"   # = followup.txt
```

Inputs must match [inputs.sha256](../inputs.sha256) (`S02/pacific_coda_data.csv`,
`S05/Haifa_annotations.csv`). recheck.py checks both, and after.py and
followup.py load through it. check2.py checks neither. Python 3 with numpy
and scipy (`scipy.optimize.milp`), tested with Python 3.13.14, NumPy 2.5.5
and SciPy 1.18.1. Each runs in under a minute.
The command in the plan names another data folder; use the one above.

Sources: [S02](../../SOURCES.md#s02-pacific-codas) (Hersh, Gero, Rendell,
Cantor, Weilgart and colleagues), [S05](../../SOURCES.md#s05-birth-encounter)
(Aluma, Baron, Barrett, Baumgartner, Beguš and colleagues; Project CETI,
the Dominica Sperm Whale Project and the University of Haifa annotation
team). Only aggregate counts and row numbers are published here.
