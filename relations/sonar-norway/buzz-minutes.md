# 257 minutes with buzzes stand as zero in the published table of the Norwegian sonar study

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), [S148M](../../SOURCES.md#s148m-norwegian-minute-records), [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) |
| For | Researchers modelling prey capture from the 2019 Norway sperm-whale tags. |
| They say | “Uncertainty in the behaviour state estimation (step 1) could be carried over to the GAMM analysis (step 2)” ([paper, §4](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/31812/Wensveen_2025_MPB_Distance-matters-to-sperm-whales_CC.pdf?sequence=1#page=9)). |
| You can now | You can now refit the 2019 buzz model with the feeding minutes recovered from the field plots. |
| Look here first | Test set: [Two-minute comparison](buzz-minutes/two-minutes.csv) shows two published zeros next to one buzz each in the OSF release. It checks the export, not the model’s result. |
| Check it yourself | Download [Supplementary_data.Rdata](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) and [OSF mtabs.rd v1](https://osf.io/download/4je7z/?version=1). In R, check `sw19_244a` on 2 Sep 2019 at 15:57 UTC (OSF elapsed minute 1237):<br>`load("Supplementary_data.Rdata"); subset(mtab, ind=="sw19_244a" & format(datetime,"%Y-%m-%d %H:%M",tz="UTC")=="2019-09-02 15:57", BUZZ_pres)[[1]]` → `0`.<br>`load("mtabs.rd"); subset(mtab, ind=="sw19_244a" & sfromtot %/% 60 == 1237, nBUZZ)[[1]]` → `1`. |
| One question | Were these minutes set to zero on purpose? |
| Found by | @sergey-nechaev ([audit](../../experiments/buzz-marks/README.md)). |
| Made by | @lemonleks, 2026-12-26: [two-minute comparison](buzz-minutes/two-minutes.csv). @sergey-nechaev, 2026-12-25: [`plots.py repair`](../../experiments/buzz-marks/plots.py) writes a local 257-mark repair and a baseline-exclusion copy. |
| Way | Code page: [dataset correction report](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issues). Journal: [article correction process](https://www.elsevier.com/about/policies-and-standards/article-withdrawal). |
| Date | 2026-03-10 — [3S4 report](https://www.ffi.no/publikasjoner/arkiv/effect-of-naval-sonar-exposure-on-killer-whales-and-humpback-whales-3s-2025-cruise-report); analysis is underway, with project end scheduled for December 2027. |
| Offered | |
| Came of it | |

The [plot audit](../../experiments/buzz-marks/output.txt) found 257 plotted buzz minutes coded zero. A local OSF comparison corroborated 203 across ten dives; 110 enter the published buzz fit (101 its baseline fit). The full join and refit are not published here.

## Small steps for others

- [ ] 15 min: Join `floor(datetime/60)` to `floor(sfromtot/60)` plus the UTC tag-on minute: `244a` 1 Sep 19:20; `255b` 12 Sep 07:11 joins OSF `255ab`. Compare depths. In the audit’s inclusive `lost from` windows with `0 marks left`, count `audits`, `nBUZZ>0`, `BUZZ_pres=0`, then apply the two published foraging masks. Return 203/110/101 or explain differences.
- [ ] 45 min: Run the [published R buzz block](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R) with original flags, the 203 matched flags restored, and the 257-mark repair. Keep states and correlation settings fixed. Compare Table 4’s received-level and distance-by-level terms.

## What is not sure

Both releases may share annotations. We do not know whether the zeros were present before export or whether the state estimates need rebuilding. No change in the paper’s conclusions is established.
