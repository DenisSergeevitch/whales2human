# Refit the sonar model with recovered feeding minutes

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), [S148M](../../SOURCES.md#s148m-norwegian-minute-records), [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) |
| For | Researchers modelling prey capture from the 2019 Norway sperm-whale tags. |
| They say | “Uncertainty in the behaviour state estimation (step 1) could be carried over to the GAMM analysis (step 2)” ([paper, §4](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/31812/Wensveen_2025_MPB_Distance-matters-to-sperm-whales_CC.pdf?sequence=1#page=9)). |
| You can now | You can now refit the 2019 buzz model with the feeding minutes recovered from the field plots. |
| Look here first | Answer: [Dive-by-dive audit](../../experiments/buzz-marks/output.txt) shows 257 minutes with plotted buzzes coded zero, including ten wholly unmarked dives. |
| Check it yourself | Load `Supplementary_data.Rdata`. In `mtab`, check `BUZZ_pres` at `sw19_244a` 2 Sep 15:57 UTC and `sw19_255b` 12 Sep 11:09 UTC: both zero. The OSF join below gives `nBUZZ=1` for both. |
| Found by | @sergey-nechaev ([audit](../../experiments/buzz-marks/README.md)). |
| Made by | @sergey-nechaev, 2026-12-25: [`plots.py repair`](../../experiments/buzz-marks/plots.py) writes a local 257-mark repair and a separate baseline-exclusion copy. |
| Way | Code page: [dataset correction report](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issues). Journal: [article correction process](https://www.elsevier.com/about/policies-and-standards/article-withdrawal). |
| Date | 2026-03-10 — [3S4 report](https://www.ffi.no/publikasjoner/arkiv/effect-of-naval-sonar-exposure-on-killer-whales-and-humpback-whales-3s-2025-cruise-report); analysis is underway, with project end scheduled for December 2027. |
| Offered | |
| Came of it | |

A local comparison with [OSF `mtabs.rd` v1](https://api.osf.io/v2/files/6ac6e05b40a132e1f4265b93/) corroborated 203 minutes across the ten dives. Of these, 110 enter the published buzz fit (101 enter its baseline fit). No join script or refit is published here.

## Small steps for others

- [ ] 15 min: Join `floor(datetime/60)` to `floor(sfromtot/60)` plus the UTC tag-on minute: `244a` 1 Sep 19:20; `255b` 12 Sep 07:11 joins OSF `255ab`. Compare depths. In the audit’s inclusive `lost from` windows with `0 marks left`, count `audits`, `nBUZZ>0`, `BUZZ_pres=0`, then apply the two published foraging masks. Return 203/110/101 or explain differences.
- [ ] 45 min: Run the [published R buzz block](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R) with original flags, the 203 matched flags restored, and the 257-mark repair. Keep states and correlation settings fixed. Compare Table 4’s received-level and distance-by-level terms.

## What is not sure

Both releases may share annotations. We do not know whether the zeros were present before export or whether the state estimates need rebuilding. No change in the paper’s conclusions is established.
