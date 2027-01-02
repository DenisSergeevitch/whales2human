# Can both an interruption and a continuation be checked?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit, before joining the results

[Shared rhythm](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question)
pauses new tests on these tags. The closest result is [#3324](../../theories/current/coda-in-progress.md#which-strong-responses-can-be-ruled-out)
on exactly these Dominica recordings. A matched ending excess that survives checking both trains on another instrument would separate a possible interruption from an ordinary ending or a continuation spliced from the other train. Does the public record even allow that check?

I know the parent's −0.52 ms comparison, its upper fractions 1/42 and 1/4, [#3393](../../theories/failed/pending-stop.md)'s 0/19 warnings, [#3729](../../theories/current/third-stop.md)'s three matches below the catalogue floor and [the tag disagreement](../../theories/failed/row-splice.md). I have inspected the parent methods, headers and first example C79. [#2506](../../theories/failed/called-over.md) required a continuation. Open #4246 studies a delay before click two and #4144 compares complete lengths. Checked the log, ledger, open PRs and #1062. No new sample or reservation. Test the scope of a bound, not a new delay cutoff.

## Published observations only

At main 26b15a6d48 use the following [#3324 summaries](../coda-in-progress/results/) and [#3074's corrected links](../../tools/coda-pairs.md), verified by SHA-256. No download. [Original credits and versions](../coda-in-progress/sources.md) include DSWP fieldwork, Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2 (separate annotation terms unclear), Jacobs et al. S06 v2 pressure and Paradise et al. S07 a2e5d6d stereo (both CC BY 4.0). Recount published summaries only. Do not copy data.

```
c8d832f6adc756a30b05159bc5eb9852f89661fc63d72c567ac258749a1d778e  risk_sets.tsv
2fd09520c75742c89238213db4d1f0bf8bf91e88af7b3a66c57c8a5f8cf6945b  cases.tsv
8022c6bf3b9998e7952109db7fb9a400b0661519ff2aaefd6c96b6318be97dd4  contexts.tsv
7f70a9420704ac968239c920f2af068d2dd34a8c883cfce6f0a8ba546af598e0  stereo.tsv
7ec9b3bed9171e1c683e7a75c7454bc6303d65ecc3a1fd7e15936cfcce267066  capacity_cases.tsv
746f90186a6a64752e4c6b3a0df0c68cf4f0487c18056e761d0af9b18423a603  prior_matching.tsv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  coda-pairs.csv
```

[One tag per date](../coda-in-progress/pending.py), sw prefixes omitted.
2014 Apr 16/24/29 = 106a/114b/119a. 2015 Mar 2/19/26/31 = 061b/078a/085a/090a, Apr 1/7/10 = 091a/097a/100b. 2016 Apr 12/24 = 103a/115b, May 12/13 = 133a/134a. Combine 090+091, 097+100 and 133+134 as in parent. Bind other tags, S01, S06, spectra, S07 and uncertain clips by encounter. No fitting or test split. Repeated animals possible.

## Forecast and comparison

Use every cases.tsv wearer row, C (here B, recipient) keyed by recipient, entrant B (here A) by entry. [Parent risk rules](../coda-in-progress/plan.md#clocks-and-risk-sets) select a unique Focal 1 role 1 start then the unique next different nonfocal role start within 2 s in tag, REC, Bout. Issue at that start, on one unshifted annotation clock, counting B clicks through equality. Require k=3 or 4, last mark 35–350 ms old, onset through decision +400 ms inside provisional wear. Report k=2 separately as a structural control, since a two-click ending can disappear from the catalogue. Test the directional warning that the row ends here, before its next mark. No expected fifth click or intended continuation assumed. No use of later marks for the warning. Flip all outcome fields and check the same warning keys. We cannot rerun raw cutoff insertion from these exports.

Compare to no start yet at exactly the same elapsed wait since k in another row of the same role and scene, same duration and wear limits, every completed gap ratio ≤1.2, up to five ranked by worst ratio, onset distance, line. Keep controls in cases.tsv order. They can come later or recur. This ranks entry above no entry at decision time. Controls evaluate the ranking retrospectively. Drop sets without controls or with nonempty broken, reporting losses. In risk_sets.tsv use 1−listed for each member (entire reconstructed row, not 400 ms truncation). Score case minus mean controls, ties zero, average by group then equally across groups. Report by tag, all discordances and deletion range. A positive gain must stay positive after any group deletion. Undefined is inconclusive.

Challenge with only controls also in prior_matching.tsv for C, no substitutions. This [prior comparison](../coda-in-progress/context.py) matches previous first gap within factor 1.2 or both missing, own and other starts in previous 10 s within one each, depths ≥1 m within 10 m and ten-second changes within 3 m at start and decision. Separately omit sets with contexts.tsv entry ms2 or shape (any same-tag cross-row contact ≤2 ms anywhere on a member, or equal lengths and each gap within 10 ms for entrants and recipients). Repeat jointly. These are retrospective diagnostics only. As a negative control assign the warning to the first matched control instead and compare with remaining controls wherever at least two exist. Compare true warning on these same sets. No causal inference.

## What survives a check of the marks?

Recount [capacity_cases](../coda-in-progress/capacity-plan.md) for S19A matched, direct and separately surface. At the parent's hypothetical 100 ms latency count possible P (blank high except wrong order), forced continuing F (certain and low ≥100 ms), rest unresolved or too early. Reproduce P/(P+F), undefined at zero. Print all P and F for k≥3. No new arrival model. The direct bounds allow 100 ppm, 15 ms timing tolerance and 30 m/20 m path allowances at 1435 m/s, surface additionally allows a missed direct mark. No established ear or motor latency.

For every set look for **different** partner lines for both A and B on one common other tag in tools/coda-pairs.csv (S19A, either orientation). A full link requires part=0, empty click_twice and together=clicks=other_clicks. Require no ms2 or shape and no dual wearer flag in contexts for a screened full pair. List B-only count discrepancies crossing k. Recount contrasts with screened full pairs. Even this does not certify assignments or validate controls. Separately list scored entry stereo.tsv supported=1 (both channel-delay differences >4 µs in magnitude with same sign, three accepted marks in both analyses, including B's next mark). This diagnostic cannot certify a stop. Never condition a stop forecast on it.

Keep all P. Of F let U lack a screened full pair. What if their continuations were spliced? Report (P+U)/(P+F) allowing all U to be stops on fixed prefixes. This is a stress scenario, not an estimate of wrong labels. Repeat with contact/shape screen only. The original sub-half ceiling after k≥3 survives each challenge only if this value stays strictly below half, including each group deletion with support. With no witness for both outcomes abstain on listener evidence. Pressure gaps, echoes, clipping, missed tails, unverified attribution, detection and movements prevent interpreting silence. Use no IPI or cross-bout identity.

## What could this study detect?

One mismatched endpoint can falsify agreement of the two tables. Four decisive cases in the published comparison cannot establish absence of a reaction. Even four independent opportunities at 5% would give just 18.55% chance of one event, two give 9.75%. These are optimistic illustrations only. No power claim or sealed data. Independently recount endpoint discordances and intersect timing witnesses using a second calculation. Run Python 3.11+ from root with `python3 -I experiments/stop-witness/audit.py`. If this only confirms an existing coverage gap, stop locally.
