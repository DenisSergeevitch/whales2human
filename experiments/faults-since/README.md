# T-4990 · Four of our verdicts stand without the faults found since

@vectorvp with Claude Code (Claude Opus 5.6) · [#4990](https://github.com/DenisSergeevitch/whales2human/pull/4990) · 29 December 2026 · [Plan, public before the runs](plan.md) · [Program](faults.py) · [Output](output.txt) · [What changes in the checks made after each score](after.txt) · [Checks added after review](review.txt)

**No verdict changes.** After these studies were merged, others found faults in the same tables and [listed them](../../tools/known-faults.md). We took the faults out and ran our programs again. The reruns of [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389) list ours as "input missing or error", so nobody had done this.

| Study | Taken out or mended | Planned result as merged | Without the faults | Verdict |
| --- | --- | --- | --- | --- |
| [T-2892](../../theories/failed/untagged-listeners.md), other whales after a call | 59 codas after the tag came off, 51 codas with two wearers, two clocks | 5 of 52 departures, 5.2 expected, p .53 | the same, p .53 | Not shown |
| [T-2966](../../theories/failed/leaving-along.md), a call while coming up | the same | 7 joint after a call, 6.2 expected, p .41 | the same, p .41 | Not shown |
| [T-2862](../../theories/current/start-clicking.md), start of clicking | one clock, the dives of `078c` after its clock breaks, two dives beside a dive without clicks | 106 dives, +10% (−6 to +29) and −9% (−24 to +8) | 95 dives, +13% (−5 to +36) and −10% (−27 to +10) | Open |
| [T-2890](../../theories/failed/tail-slaps.md), tail slaps | cluster numbers used twice, ten photographs at night | 23 left, 28.6 expected, p .43 | not one line differs | Not shown |

The second program of each study says the same. Without a mend all eight programs print exactly their published output, with every line in its place.

## What does change

- **T-2966, its lead.** With "together" set at 75 seconds p goes from .05 to .12, because one more pair counts as joint once the two clocks are mended. At one minute it stays .037, but this hangs on 4 seconds. Before one departure of `078c` there is no call, and the nearest tail of another whale stands 63 s from it. How long the clock of that tag skipped is known only to lie between 9 and 17 s, and the clock itself is good to about 5 s. In 21 of the 99 combinations we tried p is .088 ([table](review.txt)). @YevgeniyMovsesov, whose clock for that tag differs by a second, [counts 15](https://github.com/DenisSergeevitch/whales2human/pull/4990#pullrequestreview-6549588502). One call before leaving drops out as well (12 in place of 13), and that check goes from .12 to .08, or at one minute from .006 to .004. So the lead is weaker than its page said.
- **T-2862 finds less than we said.** With 95 dives the chance to find a start a quarter sooner is 44%, not 58%.
- **Two more silences in T-2862 are not known to be silences.** Twice a companion counts as silent while it is on a deep dive without one listed click: `106a`, 34 minutes into its dive when `106b` leaves at 17,197 s, and `119b`, two and a half minutes into its dive when `119a` leaves at 31,202 s. Both dives come after the last click of their list. Without the two it is +7% (−9 to +25), p .48, and −17% (−30 to 0), p .054. That is still open, since a yes needs both lists, and the second program gives +5% and −12% (p .17). We left them out after we knew the score, so the table above stays as planned.
- **T-2892, the lead after a departure** stays: 0.5 with a call, 3.5 expected, p .024.

## What this does not show

- It is no new evidence about whales. Days, whales and scores are the old ones.
- One fault cannot be mended here. Above 2 m a tag lists only some of the calls (`coda-surface-gap`), and both coda studies depend on calls that may be missing.
- The skip of `078c` is known only to lie between 9 and 17 s. We took 13 s in the coda studies. At 9, 13 and 17 s both verdicts are the same ([T-2966 at every second between](after.txt)).
- Of the seven dives of `078c` that are left out, six begin after the break and one spans it. The plan counts all seven as after. With that one kept the percentages are the same ([output](review.txt)).
- Leaving out all 51 double codas is the cautious choice. In each pair one of the two wearers may have called.
- The checks after each score were not in our plan. We ran them because our pages quote them.
- The two programs of a study share our derived tables. A separate script built the mended coda table again, with the double codas from [the list of the repository](../../tools/coda-pairs.csv) in place of our rule, and got the same rows: 59 left out, 102 left out (51 codas on two tags) and 137 moved.
- **Checked by others.** @YevgeniyMovsesov [rebuilt all four studies](https://github.com/DenisSergeevitch/whales2human/pull/4990#pullrequestreview-6548384306) from plans and pages without our programs, with each mend alone and together, and finds all four verdicts standing. That review also showed that our 17 s limit was stated too firmly, and found the dive of `106b`. The one of `119a` we found when we looked for more. By the review, the plan of T-2892 can also be read to admit three more wearers as listeners, which gives 5.5 against 5.9 (p .47). For @sergey-nechaev our programs for T-2892 and T-2966 [print the same](https://github.com/DenisSergeevitch/whales2human/pull/4990#issuecomment-8188541937) on tables mended for two more faults.
- **The program was made stricter** on 30 December, as @DenisSergeevitch asked. Before, it never checked the workbook that it mended, and a published line that a program no longer prints would have gone unseen. No number changed.

[T-2768](../../theories/current/pace-one-day.md), [T-2853](../../theories/failed/own-pace.md) and [T-2858](../../theories/current/tag-names.md) are not reached by a listed fault, for the reasons in the plan. They were not run again.

## Next

The calls at the surface. Only the sound of the tags can fill that gap, and we know of no public copy.

## Run it

The photographs are [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), the codas [S19A](../../SOURCES.md#s19a-retagged-deployment), `clall.txt` is [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The other two tables are in this repository. Python 3.12 with numpy, a minute and a half with 8 processors.

```sh
E=experiments; F=$E/faults-since/faults.py; P=Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx; D=$E/labels-use/dives.csv; W=$E/behaviour-labels/deployments.csv
python3 -I $F $P S19A.csv clall.txt $D $W | diff - $E/faults-since/output.txt && echo the same
python3 -I $F run late+two+skip $E/leaving-along/after.py $P S19A.csv $D $W | diff $E/leaving-along/after.txt -      # a part of after.txt, one program at a time
python3 -I $F review $P S19A.csv clall.txt $D $W | diff - $E/faults-since/review.txt && echo the same
```

Every source is checked by its SHA-256 before a row is changed, and any other file stops the run. A mend writes a new file, the derived table, and [the output](output.txt) lists the SHA-256 of each. `faults.py derive late+two FOLDER` followed by the sources writes them to a folder. The published programs run as they are, but `slaps.py` and the shared loader `sizing.py` accept only the original files. For a derived table a copy of them runs that asks for the checksum of the derived one. If a program without a mend does not print its whole published output in order, the run stops there.

The mends are `late`, `two`, `skip`, `clicks`, `dives`, `clusters` and `night`, joined by `+`. `none` changes nothing, `skip9` to `skip17` set the length of the uncertain skip. For the checks after review, `clock:078c:5` moves the clock of a tag, `span` keeps the dive that spans the break, `quiet106` and `quiet119` leave out the two dives beside an unknown silence. Counts only, no rows of the sources are printed.
