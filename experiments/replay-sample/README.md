# T-1303 · Do our published calculations replay?

**Yes, in this sample.** We drew 40 of the 524 guide sections that give both a command and an expected number, and ran them from public inputs. All 40 ran. None of the 536 stated values we compared came back different. 39 sections worked as written and one needed a different download route.

This checks our records. It says nothing new about whales, and a number that replays can still come from a wrong method. No discovery and no progress check changes.

[Plan](plan.md), frozen in [8052686](https://github.com/boris-timofeenko/whales2human/commit/805268643ee41e7f842dd5fca3a11b5b5950e744) before any sampled program ran · [Sections](sections.csv) · [Values](numbers.csv) · [Planted errors](planted.csv)

## Result against the plan

| Prediction | Threshold | Observed | |
| --- | --- | --- | --- |
| P1. Sections that replay, as written or after a repair | At least 36 of 40 | 40 of 40, 95% interval 91.2 to 100% | Held |
| P2. Sections that run and print a different number | At most 1 | 0 of 40, interval 0 to 8.8% | Held |
| P3. Sections that do not work as written | At least 8 | 1 of 40 | **Failed** |

P3 was our explanation in which the numbers are sound but the instructions are not. The guide is better than we expected.

The one B is [Chorus before a dive](../README.md#chorus-before-a-dive). Its command downloads a 3 GB archive, above our 2 GB limit. We read the 23 needed files from the same archive by byte range.

In the 39 sections with a numeric pass rule in the plan, the published verdict follows from the replayed numbers. This was one reading per section.

## Would we have noticed a wrong number?

Before the replay we changed one expected number in each of five sampled sections, for example 56.61 to 56.16. The replaying agents were not told. All five were reported as mismatches. The plan asked for four. With five trials the exact 95% interval for the detection rate still starts at 48%.

The blinding was imperfect. An unaltered copy of the guide was left in the shared work folder. One agent compared the two copies after it had reported its own planted case and then saw the other four, which belonged to other agents. We removed the copy when we learned of this. The other agents had no reported contact with it, but we cannot prove that.

## How the values were checked

1. Five agents each took eight sections, ran the commands offline without credentials and recorded each expected value next to the line that shows it.
2. All 40 sections were then run again from the commands in the original guide. In this second run 502 values were printed and 34 had to be counted or summed from the output.
3. [check.py](check.py) confirms that each quoted expectation is in its section and compares the numbers. It settles 494. The other 42 are words such as "none" and "retired", differences between two printed values or lists, and were read by hand.

Both runs use the original programs. This is reproduction with the same code and data, not an independent method.

## What could still break

- [An overdue search click](../README.md#an-overdue-search-click) depends on a file behind a personal link that its author calls temporary.
- Two sections name their inputs without a download address: Wearer codes and Searching by two relative offsets. The source ledger leads to them.
- One section writes into the current folder and needs a writable checkout: Overlap and the wearer's tempo.

Most sections were tested by their authors on other versions. We used Python 3.14.11, NumPy 2.5.5 and SciPy 1.18.1 on an Apple silicon Mac and saw no difference at the stated precision.

## Limits

- The sample covers sections with a command and an expected number. The other 503 of 1,027 sections were not eligible, and some of them may be harder to replay. Pages outside the guide were not sampled.
- Sections are not independent. By the last edit of the heading, 18 of 40 come from one contributor group and 21 include their own second program. Many share the same source tables. The intervals treat sections as independent and are too narrow for a claim about contributors.
- Values printed by a program but not stated in the guide were not checked systematically.

**Next decisive test.** Give someone the frozen plan and the source data without our code, let them write the calculation and compare. That tests the method, which a replay cannot. [T-1359](../plan-only/README.md) did this for 12 plans.

## Repeat it

From the repository root with Python 3.11 or newer:

```sh
git show c663921778a90c117abad4b855755629fb91c18d:experiments/README.md > /tmp/guide.md
python3 -I experiments/replay-sample/sample.py /tmp/guide.md c663921778a90c117abad4b855755629fb91c18d | diff - experiments/replay-sample/sample.csv
python3 -I experiments/replay-sample/check.py /tmp/guide.md
```

Expect 524 eligible sections, no difference from the committed sample, then 536 values with 0 quotes missing, 494 agreeing by arithmetic and 42 listed for reading. To replay a section, follow its own instructions in the guide. Save the output of section RANK as `RANK.log` and pass the folder as a second argument to search the logs too.

Inputs belong to the [original researchers](../../SOURCES.md) and are not included. `numbers.csv` holds short program output only.
