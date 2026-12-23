# T-1541 · Do our pages say what the cited papers say?

@sgordeychuk with Claude Code · 22 December 2026 · [#1541](https://github.com/DenisSergeevitch/whales2human/pull/1541) · follows [T-1303](../replay-sample/README.md) and [T-1359](../plan-only/README.md)

**Mostly yes. We found no statement that its paper contradicts, and five of 55 that stretch their paper.** We took 64 statements about published papers from 39 of our pages. Two agents read each one against the paper. Of the 55 that could be checked, none was a major error and five (9.1%) were minor ones. None of the five is a wrong number. Each says a little more than the paper does.

**How good that is depends on how strict you are.** Counting every loose word as an error gives 12 of 55 (22%). Medical journals have [16.9% wrong and 8.0% seriously wrong](https://doi.org/10.1186/s41073-025-00173-z). So we cannot say that our pages are better or worse than journals overall. Serious errors do look rarer here.

The five statements and two loose ones are corrected in this PR. No verdict, discovery or progress check depends on them. This says nothing new about whales.

[Plan](plan.md), frozen in [e258982](https://github.com/sgordeychuk/whales2human/commit/e258982c6) before any paper was opened · [Statements](statements.csv) · [Every grade and note](answers.csv) · [My decisions](decisions.csv) · [Instructions to the readers](rules.md) · [Texts used](texts.csv)

## Result against the plan

| Prediction | Threshold | Observed | |
| --- | --- | --- | --- |
| P1. Major errors | At most 10% | 0 of 55, 95% interval 0 to 6.5% | Held |
| P2. All errors | At most 16.9% | 5 of 55 = 9.1%, interval 3.0 to 20.0% | Held, but the interval includes 16.9% |
| Control: altered statements caught by both readers | At least 10 of 12 | 12 of 12 | Passed |

| Other counts | |
| --- | --- |
| One statement per page | 3 of 36 = 8.3%, interval 1.8 to 22.5% |
| Strict, loose wording is an error too | 12 of 55 = 21.8%, interval 11.8 to 35.0% |
| Worst case, all nine unchecked statements wrong | 14 of 64 = 21.9% |
| Altered in one detail only, such as 427 s to 472 s | 8 of 8 caught by both readers |

The two readers agreed on 84 of 87 items. In the control, two of the true statements (ranks 28 and 94) were already flawed, so catching their altered versions proves less. Without them it is still 12 of 12, with the next two in order. The notes name the altered detail every time.

## The five errors

| Rank | Page | We said | The paper says |
| ---: | --- | --- | --- |
| 5 | [Published findings](../../discoveries/published.md) | Watkins and Schevill 1977 support coda types | Stereotyped patterns that "appear to be unique to individual whales". The abstract has no types |
| 19 | [Published findings](../../discoveries/published.md) | Oliveira et al. 2016 support cues to the unit and the individual | Individual cues in five tagged whales. For the unit, results only hint at an effect |
| 28 | [Role from voice](../../theories/current/role-from-voice.md) | Gero et al. 2016 studied three units | Nine units. The age comparison uses three |
| 34 | [Literature map](../../LITERATURE.md) | Hydrophones plus video, errors reach 26% | 26% is for sorting by sound alone, in the hardest of the scenes |
| 94 | [Reply gap](../../theories/current/reply-gap.md) | Distance bins of 100 and 500 m, as in meerkat studies | Bins up to 50 m from GPS collars. The limits are ours |

Two of the five stand on the page that had the most review. All five have the right source and right numbers and lose a condition: which whales, which step, which part of the study.

Seven more were graded supported with a remark that the wording is loose: ranks 17, 18, 42, 50, 53, 65 and 83, listed in [decisions.csv](decisions.csv). I corrected ranks 18 ("weak" where the abstract has "moderate intensity") and 53 (the paper does not name the tag version). The other five are fair in context.

## The identifiers

All 224 DOIs and arXiv numbers on the pages were compared with their registry records. None leads to the wrong work. [registry.py](registry.py) flags 24 for a closer look:

- `10.5281/zenodo.21891186` does not resolve. The [ledger](../../SOURCES.md#s130-mauritius-sparring) already says so.
- `10.6084/m9.figshare.N.vV` is a pattern in the ledger and not a link.
- Four data sets on [one page](../galapagos-ocean/README.md) were linked without their authors. The names are now there.
- The other 18 are correct. The script could not match them, for example because the ledger names a company in English and the registry in Chinese.

## A first reading that did not count

The first eight readers were not fully blind. The agent software shows each agent the git status, and the title of my last commit was "Settle which altered statements count before the reading starts". They could not see which statements were altered, and none opened the plan or the key. But they knew that some had been altered on purpose. I noticed after joining the grades, set the reading aside, [amended the plan](plan.md#amendment-after-the-first-reading-22-december-2026) and repeated it with eight fresh readers and a neutral git status.

It mattered. The first readers flagged one true statement together, the second readers four. Both caught every altered statement that could be checked. Anyone who hides test items from an agent in this repository should look at what the git status gives away.

I had seen the first result when I started the second. The thresholds, statements and texts are the same, and the first reading looked better for us.

## What this does not show

- **Not checked.** Nine statements: ranks 25, 27, 31, 60, 69, 85 and 103 need a full text where I had only the abstract, and rank 33 had no text. For rank 11 everything matches except one number that is printed inside a figure. Ten of the 55 were settled by an abstract.
- **Some of those papers are open.** Their sites refuse automated downloads, and I did not work around that. The plan's amendment says 41 full texts and 14 abstracts. The right numbers are 39 and 16.
- **One model family.** All readers and I are Claude models. The control shows that they catch a changed number or a reversed claim. It does not show that they notice every missing condition, and the two readings differ on just that. Twelve of 55 may be closer to what a strict human would find.
- **I decided two split cases**, ranks 11 and 19, and which remarks count as loose.
- **Only blocks with a DOI or arXiv link** are in the frame. Statements that cite a paper through the ledger are not, and neither is what our pages conclude from a paper.

**Next decisive test.** Someone with library access grades the nine open statements and a random ten of the 50 that passed, without seeing our grades. If two or more of those ten turn out wrong, the readers are too lenient.

## Repeat it

From the repository root, Python 3.11 or newer, standard library only:

```sh
python3 experiments/source-quotes/sample.py | diff - experiments/source-quotes/sample.csv
python3 -I experiments/source-quotes/grade.py
python3 experiments/source-quotes/registry.py
```

Expect 159 papers, 454 pairs and 111 after the caps with no difference, then the counts above, then 224 identifiers and 24 flags. [works.py](works.py) fetches the registry records again. To repeat the reading, put the texts from [texts.csv](texts.csv) in one folder per paper and run [packets.py](packets.py) on it. The papers belong to their authors and publishers and are not included. Choosing the 64 statements from the 111 blocks, grading and the two decisions were done by reading.
