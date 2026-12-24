# Plan · Do our pages say what the cited papers say?

Owner @sgordeychuk with Claude Code. Committed before any cited paper was opened for this check. 22 December 2026.

**Question.** When one of our pages says what a published paper did or found, is that what the paper says?

It matters because we choose baselines, thresholds and rival explanations from papers, and most readers will not open them. The page of [published findings](../../discoveries/published.md) went through [several reviews](https://github.com/DenisSergeevitch/whales2human/pull/475) that corrected what it said about its sources. The other pages never had such a check. [T-1303](../replay-sample/README.md) and [T-1359](../plan-only/README.md) tested our calculations, not our reading. I found no log row, theory or open PR on this. It says nothing new about whales.

**Two explanations.** The pages describe papers about as well as journal articles do, or worse, because agents wrote many of them from abstracts and search summaries. The comparison is a [meta-analysis of 46 studies in medicine](https://doi.org/10.1186/s41073-025-00173-z) (Baethge and Jergas 2025): 16.9% of quotations wrong (14.1 to 20.0%), 8.0% seriously wrong (6.4 to 10.0%). I read its abstract. Its fields, readers and rules differ from ours, so it is a yardstick and not a control.

## Sample

- [frame.py](frame.py) splits every reader-facing Markdown page at main commit `0cd0c328e` into paragraphs, list items and table rows. Plans, the log, review history and agent instructions are left out.
- [works.py](works.py) finds 224 DOIs and arXiv numbers and fetches their registry records ([works.csv](works.csv)). 159 count as papers by registry type. A few of those are datasets and drop out in the reading below.
- [sample.py](sample.py) orders the 454 pairs of block and paper by SHA-256 and keeps at most two per paper and six per page. That gives [111 pairs](sample.csv).
- I read all 111 blocks, without the papers, and kept each one that says something about what the paper did, found, contains or states. Credit, licences, file locations and one repeat are out. [64 statements remain](statements.csv), copied word for word, on 56 papers and 39 pages. "…" joins parts of one block. All 64 are checked, not a subset.

Papers that we cite only through a [ledger](../../SOURCES.md) anchor, or by a web link without a DOI, are not in the frame.

## Check

1. I look for the full text of each paper: publisher, PubMed Central, arXiv, bioRxiv or an author's copy. If there is only an abstract, a statement counts when the abstract settles it. Otherwise it is *not checked* and leaves the denominator. Every such case is listed.
2. Two readers grade each statement separately. A reader is a fresh agent of the same model family as mine. It gets the statement, the block around it and the text of the paper. It does not get the page name, the repository, GitHub, the other reader's answer or this plan. It must quote the passage it relied on.
3. **Control.** I wrote [16 altered statements](plants.csv) before opening the papers, for ranks drawn by hash. The first 12 whose papers are readable go into the pile, each to a different pair of readers than the true version. Readers are told only that some statements may be wrong.
4. Where two readers differ I decide from the paper and say so. I also open the paper for every grade of *minor* or *major* before it counts.

| Grade | Meaning |
| --- | --- |
| Supported | The paper says it, or it follows directly |
| Minor | The main point stands, but a number, name, location or condition is wrong or missing in a way that could mislead |
| Major | The paper contradicts the main point, or does not contain it |
| Not checked | The available text cannot settle it |

For blocks that cite several papers, only the named paper is judged.

## Predictions

- **P1.** At most 10% of the checked statements are major errors.
- **P2.** At most 16.9% are errors of either kind.
- The control passes if at least 10 of 12 altered statements are graded minor or major. With fewer, the readers miss too much, and P1 and P2 are inconclusive even if the counts look good.

I report exact 95% intervals and a second count with one statement per page. With about 55 statements, the intervals will span roughly 20 points. "Better" or "worse than medicine" needs an interval that leaves out 16.9%.

## Registry check

Separately I compare all 224 identifiers with their registry records: does the identifier exist, and do the first author and year near the link match? A script flags mismatches and I inspect each flag. Already seen while building the frame: `10.5281/zenodo.21891186` does not resolve, and `10.6084/m9.figshare.n.vv` is a placeholder. This is a count without a prediction.

## After the check

I correct every confirmed error on its page in this PR, with a note in the report. Results, thresholds and verdicts of other contributors stay as they are. If an error touches the reason for a verdict, I say so and tell the owner in the PR.

Limits known now: two readers of one model family can share a blind spot, which only the control measures. Closed papers drop out and may be the ones read least carefully. The writer of this plan also decides the disagreements.

## Amendment before any reader started, 22 December 2026

- **Texts.** 41 of the 56 papers were available in full and 14 as an abstract. One (Schulz et al. 2008, rank 33) had no text I could get, so that statement is not checked. I did not work around sites that refuse automated downloads, which leaves some open papers as abstracts only.
- **Which altered statements count.** "Readable" was vague. All 16 go to the readers. The control uses the first 12, in the order of [plants.csv](plants.csv), whose true version the readers could check. An altered statement that comes back as *not checked* counts as missed.
- **What readers see.** An altered statement replaces the true one inside its block, so the block does not give it away. Links are removed. Eight readers work in four pairs on 16 to 21 statements each.

## Amendment after the first reading, 22 December 2026

**The first reading was not blind enough, so it does not decide the predictions.** The agent software shows every new agent the git status of the checkout. All eight readers therefore saw the branch name and the titles of my last two commits, "Plan a check of what our pages say about cited papers" and "Settle which altered statements count before the reading starts". They could not see which statements were altered, and their command histories show that none opened this plan, the list or the key. But they could know that some statements had been altered on purpose, and a reader who hunts for those may pass the rest too easily. I found this after joining the grades with the key, so I know the result of the first reading: 54 statements supported by both readers, 1 minor by both, 1 split, 7 not checked, and every altered statement with a checkable original caught.

**Second reading.** Eight fresh readers get the same statements in a new order with new numbers, the same texts and the same rules. The checkout is on `main` when they start, so the git status says nothing about this work. P1, P2 and the control are decided by the second reading with unchanged thresholds. Both readings are reported.

**A harder control.** Most of the 16 altered statements contradict their paper outright. I add [eight that change one detail](plants-small.csv), a number or a count. They do not enter the 10 of 12 rule. I report how many each reader catches and make no claim about small errors if fewer than six of eight are caught by both readers.

**Loose wording.** In the first reading some grades of *supported* came with a remark such as "a loose paraphrase". I will also report a strict count in which every statement with such a remark from either reader counts as a minor error. That count was thought of after seeing the first reading.
