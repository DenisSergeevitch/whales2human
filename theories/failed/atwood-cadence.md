# T02 · What drove the ATWOOD cadence contrast?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and amendments](../../experiments/atwood-cadence/plan.md)

**Local cancellation is visible but fragile.** Three overlapping comparisons near the end of the selected section supply 82% of the reduction against short shifts. The calls do not reliably converge. Neither a particular partner nor a shared cause is identified. This is a retrospective audit prompted by an 8.4% pooled reduction that fell to 0.1% outside this section. Selection on that result precludes confirmation.

## Reconstruct the sample

[S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al., and [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., use Gero and DSWP fieldwork. Restore sw061b00 sections by tag onset as in [T-1028](../../experiments/half-second/sections.py). Reuse one view on April 16, 24 and 29 of 2014 and March 2, 19, 26 and 31 of 2015 (106a, 114b, 119b, 061b, 078a, 085a, 090a). Collapse zero intervals. Exclude three incomplete blocks as in [#1287](rhythm-roles.md) and break at gaps under 10 ms. No new dates.

In REC link consecutive calls of each local role only across positive end-to-start gaps up to eight seconds. At each wearer B onset choose the latest other call A ending strictly after the previous B end and before this onset. Reject ties. Require two preceding linked calls on both sides. Compare old and new periods between starts. Each change x or y is log(new/old). Score mean |x+y|, smaller for changes balancing on the log scale. Circularly shift intact A histories within role and section, including zero, and average all shifts. This comparison uses realized periods and selected boundaries. It is not a prospective forecast.

Seven days reproduce 131 trials (.25411 vs .27745). In sw061b003 on 2 March 2015, 724 calls yielded 36 trials using 138 distinct rows. Six-row windows overlap. Role numbers need not be persistent individuals.

## 1. Locality

| Shift group | Movable trials | Observed | Shift mean | Reduction |
|---|---:|---:|---:|---:|
| Whole section by role | 35 | .16819 | .25232 | 33.34% |
| Fixed 60 s bins | 28 | .16819 | .21714 | 22.54% |
| Split same-role trials at gaps over 30 s | 30 | .16819 | .21911 | 23.24% |
| Split at gaps over 8 s | 24 | .16819 | .20869 | 19.41% |
| Eight seconds, omit final group | 21 | .15411 | .16206 | 4.91% |

Singletons contribute equally to both sides. Four of eight movable short groups contributed positively. Of 5,184 combinations of short shifts, 393 scored as low or lower (7.58%). Local reduction cleared the planned descriptive five-percent threshold but missed it after omitting the largest contributor. Its three trials ending at rows 1159, 1161 and 1164 supplied 1.196 of 1.458 summed reduction. Dropping both trials containing 1158 gave 4.56%. Requiring A to begin after the prior B end gave 13.02% on 19 trials. Restricting to two marked roles throughout the six-call span gave **19.11% higher** loss on just ten trials. The latter changes the sample and does not prove a third role caused the effect.

**Leading example.** Times are seconds on the tag clock, header row 1. Other role 2 started rows 1153, 1155 and 1157 at 18029.2706, 18036.8289 and 18040.0928. Its period shortened from 7.5583 to 3.2639 s. ATWOOD started rows 1156, 1158 and 1159 at 18038.3308, 18040.1425 and 18044.7744. Its period lengthened from 1.8117 to 4.6319 s. Role 3 also started at 18032.9279. Row 1158 began 49.7 ms after 1157 and ended before 1157 finished. Arrival times do not establish who heard what first. One unusually early mark can shorten one period and lengthen the next without any adjustment by the other role.

## 2. Shared conditions

[Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, S06 v2](../../SOURCES.md#s06-depth-and-posture). Align 10 Hz samples assuming tag-on origin as in [entry motion](../current/entry-motion.md). For the preceding ten seconds summarize median pressure depth and pitch, difference of last and first second median depths divided by nine, RMS norm of successive acceleration differences and count of earlier starts. The leading trial's median depth was 4.56 m with vertical rate −.038 m/s.

Depth spanned 1.48–142.93 m. Rotating within depth bins below 10, 10 to under 50 and 50 m or more gave 22.87% reduction. Within movement or activity halves, 32.12% and 33.08%. Depth-bin reductions were +59.57%, −23.58% and +17.09% on 4, 7 and 25 trials. Three shallow cases share the same final group. Nearest other same-role trial in standardized five-feature space gave .17103 vs .25705 on 35 matchable cases. Controls can repeat. Moving sensor windows ±2 s gave control means .23647 and .25066. Sensor alignment is assumed, only ATWOOD is measured and none of these comparisons isolates causation. Recorded context did not fully explain the section contrast.

## 3. Convergence

The absolute log period ratio fell on average from .21185 to .16743. Only 16/36 became closer, below the required 55%. Short shifts gave 52.08% closer with final distance .15804. Opposing directions were common (22/36 vs 49.54% under short shifts) but can also drive periods apart. In the last comparison ending at 1164, the periods moved from 6.733 and 3.5713 s to 4.2631 and 3.7582 s. Selection of a fresh A completion inside the B gap constrains both histories. The section gives no consistent advantage in convergence over local controls.

## 4. Partner identity

Role 2 accounted for 25 trials (40.03% reduction against whole-section shifts), role 3 for ten (17.29%) and role 4 for one with no contrast. All 138 source calls matched the S01 dialogue role at the same onset. All 73 nonwearer calls had IDN zero in S19A and in the same-date S01 catalogue by codaNUM2018. Of 65 wearer calls 64 matched ID 5586 and one lacked a catalogue match. This is shared annotation evidence. As in the [sender audit](../current/partner-switch.md) and [two-tag review](../current/two-tag-labels.md), no independent localization assigns the partner here. Test a fixed window on multiple new days with synchronized localized callers, concurrent movement of both and blind annotation of overlapping clicks.

## Replay

Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and curl. [Versions and hashes](../../experiments/inputs.sha256). No original tables or traces included. Consult source terms before redistribution. No manual steps.

```sh
D=$(mktemp -d)
base=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
curl -fsSL --retry 2 "$base/sperm-whale-dialogues.csv" -o "$D/dialogues.csv"
curl -fsSL --retry 2 "$base/DominicaCodas.csv" -o "$D/DominicaCodas.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
curl -fsSL --retry 2 https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/85d44da1-2cd0-4687-88bf-d35bede7abf4/file_downloaded -o "$D/sw15_061bprh10.mat"
python3 -I experiments/atwood-cadence/run.py "$D" > "$D/out"
python3 -I experiments/atwood-cadence/check.py "$D" "$D/out"
```

Codex designed and ran both programs. Case rows show role, six CSV row numbers, issue time, contribution against full-section shifts, context and four periods. The second implementation uses integer clocks and independently builds triples, checks all selected rows and median depths, then enumerates local shifts. Expect verified 724 36 138 and exact 393 5184. This checks computation on the same observations.
