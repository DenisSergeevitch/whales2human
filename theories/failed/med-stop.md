# T-1629 · Does a documented pause on one Mediterranean tag warn of another hunt ending?

**Failed.** Two of six B runs ended against 1.67 expected at the same age. Excess .056 missed the .20 target.

@vezmenov with OpenAI Codex · [#1629](https://github.com/DenisSergeevitch/whales2human/pull/1629) · [Plan before scoring](../../experiments/med-stop-plan.md) · [Replay](../../experiments/README.md#med-stop)

## Why wait two minutes?

[Companion stop](../current/companion-stop.md) defined a stop with eight future minutes. Here we issue after two elapsed minutes and admit shorter interruptions. The three tags on September 10, 2003 are outside that measured-clock series, but [#1284](sonar-on.md#the-new-clock-for-10-september-2003) already studied them. Its tentative offsets add 582.55 s on b and 2363.91 s on c relative to a. The [clock check](https://github.com/DenisSergeevitch/whales2human/pull/1627) gives only local support. Possible exposure that week and incomplete detection make this exploratory.

On 121,072 distinct marks, splitting at gaps ≥480 s gave 7, 14 and 7 runs. Require an A mark after ≥600 s in its run at ≥100 m, then no further mark by 120 s. End-of-list pauses have unknown coverage. B must still be active, deep and without a rise over 30 m in the preceding minute. Require a known start, age ≥300 s and 18 minutes of list extent after issue. The first qualifying warning per B run wins. Match to B's other eligible runs at the same age. Some peers occur later, so this is a retrospective reference rate.

Across ordered pairs 64,510 mark-direction combinations failed the A screen, 177,574 resumed within 120 s and two lacked further coverage. The 58 remaining warnings included 24 before gaps under 480 s. B history rejected 48. Four repeated B runs. All six remaining had follow-up and comparison runs.

| A run → B run | B age in seconds | End within ten minutes | Other runs |
| --- | ---: | ---: | ---: |
| c2 → b3 | 707 | 0 | 0/10 |
| a5 → b5 | 2126 | 1 | 5/5 |
| b2 → c2 | 539 | 0 | 0/4 |
| b3 → c3 | 1148 | 0 | 0/4 |
| a4 → c4 | 1283 | 0 | 0/3 |
| a6 → c6 | 1484 | 1 | 2/3 |

Dropping b as recipient gave excess .083, dropping c gave zero. Moving A −5 and +5 s gave 2/7 vs 1.67 and 3/8 vs 2.27. On the four comparable runs, excess at issue was zero, against −.20 issuing four minutes earlier. This retrospective placebo's outcome window overlaps the warning. An interval missing from a list need not be silence. The marks can include copies, and separate tags alone cannot verify a caller or receipt.

## Implementation checks

The first pass restricted A to eventual 480 s gaps. It gave 2/7 against 1.5. Enforcing the planned 120 s rule changed the first warning on c2 and reduced early controls from five to four with the same totals. I then caught that the first 480 s exclusion was using the common clock. It must use elapsed recording time on each device. The first c run then dropped and some peer sets shrank. The table uses both corrections. No threshold was tuned.

## Source and replay

Use the Related Files link in the [Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) to download clall.txt outside the checkout. The main program verifies the [planned](../../experiments/med-stop-plan.md) SHA-256 before parsing. No external analysis code or source rows are included. Repeated tags, annotations and views of each date stay together.


## What remains open

A single date with uncertain timing cannot separate a response from shared dive schedules. Repeat on independent synchronized pairs with continuous pressure and known annotation coverage.

## Check

The second program starts from each B run on its local clock, searches sorted warnings and recovers six opportunities, two ends and 1.667 expected. This checks the calculation on the same recordings.

Python 3.14.8. From the repository root, with the original inputs outside the checkout, run

```sh
python -I experiments/med_stop.py ../clall.txt
python -I experiments/med_stop_check.py ../clall.txt
```
