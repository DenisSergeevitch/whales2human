# Plan · Does each whale's voice marker confirm the tag-wearer label?

Frozen before any inter-pulse interval (IPI) distribution was computed or viewed. Owner: @siriusfreak. Agent: Claude Opus 5.5 chose the question, wrote this plan and will implement the audit; a second, independent implementation will recount the decisive numbers. Track ID: `[NEW]` until a PR number exists.

## Why this question

Every recipient test in the open PRs (#1–#45) treats role `1` in the [S01 dialogue table](../SOURCES.md#s01-dominica-dialogues) as the tagged whale and any other role as a different animal. #21 showed that the same calls can carry role `1` on two tags. If the wearer label is wrong for a meaningful share of calls, "the listener heard the other whale" becomes "the listener may have heard itself", and those tests lose their premise. No open PR uses a physical, caller-specific acoustic marker to check the labels.

A sperm whale click is a short train of pulses. The gap between pulses (the IPI) is set by the length of the spermaceti organ, so it differs between animals of different size and stays stable over days. The [Assayag et al. retagged DSWP table](../SOURCES.md#s22-dswp-retagged-table) lists per-click IPIs (`IPI1`–`IPI40`) for 3,933 codas on 22 tag deployments, together with the wearer's name and ID.

This is an **audit of caller assignment**, not a forecast of a recipient's behaviour. It decides whether recipient tests built on role `1` stand on a supported premise.

## Two explanations, different predictions

- **A · Role 1 is the wearer.** On a day with two tags, a call labelled focal on tag A, when heard on tag B, carries an IPI closer to wearer A's usual IPI than to wearer B's. The same named whale has a similar IPI on different deployments, closer than different whales are to each other.
- **B · Role 1 pools the loudest or nearest caller.** Far-view IPIs of "focal" calls match the other wearer or a third animal as often as the labelled one. Named whales do not match themselves across deployments better than different whales match each other.
- **Strongest rival to reading the IPI at all · recording geometry.** A tag on the caller's own body records the click from behind the head, so its IPI could be biased relative to a far recording. If the bias is large, focal and non-focal IPIs differ for reasons unrelated to identity. The cross-tag comparison measures that bias directly.

## Data, unit and counts

- Input: `dataset/dswp-2014-2016-retagged-maor-2025.csv` at commit `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Read as text with the standard library. The repository's notebook is neither opened nor run.
- Unit: one coda row as recorded on one tag. A call heard on two tags is two rows and one call. Report counts per row, per linked call, per tag deployment, per named whale and per date.
- Coda IPI: median of the nonzero `IPI1`–`IPI40` values, in milliseconds. Abstain if none.
- Tag signature `F_t`: median coda IPI over focal (`Focal == 1`) rows on tag `t`. Requires at least 10 focal rows with an IPI; otherwise the tag has no signature and abstains.
- Measurement tolerance `δ`: the larger of 0.05 ms and three times the median within-coda absolute deviation of the click IPIs from their coda median, computed over all rows, with no use of labels.
- Date fields: the table writes some months in Hebrew (`מרץ` March, `מאי` May); normalise to ISO dates.
- Join check: match rows to S01 on (`REC`, `TsTo` to 1 ms). Report matches and the agreement of S01 `Whale == 1` with `Focal == 1`.

## Tests and decision rules

**P1 · Within-tag purity (descriptive, possibly circular).** For each tag with a signature, the share of focal rows within `2δ` of `F_t` and the share of non-focal rows within `2δ` of `F_t`. If the original annotators used IPI to assign the focal label, this test is circular. It is reported, not used for the verdict.

**P2 · Cross-tag far view (primary, decisive).**

1. Link calls between two tags on the same date without using roles or IPI: same `nClicks` ≥ 3, every gap differing by < 2 ms (the [W01 duplicate rule](README.md#which-recordings-count)). For each tag pair, estimate the clock offset as the median of `TsTo_B − TsTo_A` among candidate matches within the densest 2-second window, requiring at least 5 candidates. Accept candidate links within ±1 s of that offset. Keep mutually unique best matches by smallest maximum gap difference.
2. For each accepted link with exactly one focal side (tag A focal, tag B non-focal), with both tags having signatures and `|F_A − F_B| > 4δ`: the link **agrees** if the IPI measured on B is closer to `F_A` than to `F_B`.
3. **Pass:** pooled agreement ≥ 80 % and the Wilson 95 % lower bound > 50 %, and no date with ≥ 10 discriminable links below 50 %. **Fail (counterexample to role 1 = wearer):** pooled agreement < 80 %, or a date with ≥ 10 discriminable links below 50 %. **Inconclusive:** fewer than 20 discriminable links in total.
4. Report every disagreeing link with row locators. Report separately: the doubly credited links (both sides focal, as in #21), stating which wearer each far-view IPI supports, and links with neither side focal (whether either view matches a wearer signature).
5. Geometry check: for every link, the signed difference between the IPIs measured on the two views. If the median own-view minus far-view difference exceeds `2δ`, rerun step 2 after subtracting that median as a **sensitivity analysis**. The primary verdict stays uncorrected.

**P3 · Same whale on different deployments (secondary).** For each named whale (`IDN` ≠ 0, 9999) with signatures on ≥ 2 deployments, the absolute difference of signatures. Null: all pairs of signatures from different named whales. **Pass:** each same-whale difference lies below the 10th percentile of the different-whale differences. **Fail:** any same-whale difference exceeds the median of the different-whale differences. Otherwise inconclusive. Report the date gap; a young whale can grow between 2014 and 2016.

**Uncertainty and dominance.** Per-date tables for P2, the Wilson interval, and the result without the date contributing the most links. Without sw061b (about a third of all rows) for P1.

## What has already been seen

- Coda timings and role labels in S01 have been used by dozens of PRs, including the #21 double credits on 29 April 2014.
- Before writing this plan I tabulated the table's tag, date, name, `IDN`, `Focal` and `Whale` counts, and saw the IPI values of the first two rows while printing the header (about 3.1 ms, focal, sw061b). No IPI distribution, signature or comparison has been computed.
- The 2015-04-01 and later dates were scored by F04 for a different outcome (coda type vs dive state). This audit asks a different question, but a reader should treat everything here as **exploratory with respect to timing**, and **pre-registered with respect to IPI**.

## What this cannot show

Agreement would confirm that role `1` usually marks the wearer on these tags. It would not show that any whale heard or responded to anything. It cannot rule out that annotators used IPI when labelling; only P2 and P3 are independent of the labelled view. The tags come from 14 named whales in one population, and 8 multi-tag days supply all cross-tag links.
