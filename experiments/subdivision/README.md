# Two short gaps, not a fixed finish

**The opening predicted the last interval better than the idea of an extra click squeezed into a fixed beat. The preceding voice did not improve the fine timing forecast.** This is an exploratory test of annotated rhythm, not a translation. Nothing here warrants a listener check, a changed discovery or a progress-bar change. Local follow-up to the split/switch question [7] and a related omission challenge [8].

## The transfer test: could the same formula work elsewhere?

T-1422 · [PR #1422](https://github.com/DenisSergeevitch/whales2human/pull/1422) · @ERuban with Hermes (OpenAI Codex) · [Public plan](https://github.com/ERuban/whales2human/blob/2249c5fec0351c91f0b2f18c1db50ca021210b67/experiments/subdivision/transfer-plan.md) · [Output including all Pacific dates, losses and omission ranges](transfer-results.txt)

**Inconclusive across oceans.** The screen itself rarely transfers. Of 7,005 complete-date Pacific fives, 6,911 survived near-copy screening, 545 had the specified slow opening, and just **12** also had an early fourth. The floor was 30 cases, five dates and three years. We had nine dates in seven years but missed the case floor. Removing thinning still gave 12. No broader cutoff substituted. The published Pacific table and Caribbean FULL catalogue differ in coverage and annotation; this is not evidence for a dialect or a population difference.[2][14]

Following the square-root comparison in T-719, add one fixed rival. That work scaled a partner call's gap in matched pairs; here we predict an absolute gap directly. No matching on type, no Pacific fit and no ending label in a predictor. Using seconds, the training median of d/√h on the same 976 calls gives **0.2891134 √h**. The outcome is still conditional on a completed five.[12]

| Panel | Eligible / dates | Proportional | Square root | Constant | Repeat | Learned end |
|---|---:|---:|---:|---:|---:|---:|
| Other S01, transfer screen | 925 / 10 | 15.46 | 15.04 | 27.99 | 19.02 | 41.38 |
| S28V late | 878 / 33 | 24.46 | 21.07 | 27.92 | 24.72 | 47.11 |
| S02 Pacific, insufficient support | 12 / 9 | 206.74 | 200.54 | 200.34 | 173.79 | 249.03 |

All entries are mean absolute errors in ms with equal date weights. In the Caribbean, the proportional rule beat the endpoint but not every alternative. In late FULL the square root saved 3.39 ms over proportional (paired date bootstrap 95% interval 1.53 to 5.28 ms). In the other dialogues the saving was 0.42 ms (−3.29 to 3.91); pooling individual calls instead reverses that small advantage. These are spent comparisons. The transfer plan thins every catalogue, so S01 now has 925 rather than the original 927 calls; the earlier results below keep their original samples.[1][2]

In the Pacific, proportional lost to repeating c on 11/12, to square root on 10/12 and to the learned endpoint on 2/12. On line 6732 the last gap was 401.65 ms. Proportional predicted 221.97, repeating c predicted 316.21. Dropping the largest date (three calls) left 224.94 vs 195.34 ms for those two rules. Neither prespecified transfer question can pass the support gate. No positive claim for repeat, the square root or a fixed endpoint. `False` in the two decision fields means the criteria were not all met; when support itself is false, the verdict is inconclusive. Intervals resample whole dates, not independent animals.[14]

All 24,237 S02 v2 rows entered the inventory; remove 37 partial/inconsistent dates per the [overlap ledger](../../SOURCES.md#which-recordings-overlap) and 17,195 other lengths. Some Pacific years precede the training years: this is geographic transport, not future-calendar validation. No S03; Galápagos is not counted twice. Near-copy screening of completed calls can use the true ending even though the predictor cannot. The raw sensitivity removes that step. No click detection, path or caller assignment was attempted on the Pacific table.[6][14]

## Why the example is misleading

S01, `sw061b003`, source lines 672 and 674 (header = 1), same local role 2 with a different role in between. The four-click call took **1,158.0 ms**. The five took **1,177.6 ms**. Align the starts and the ends nearly coincide. But the longer opening in the five partly cancels a *shorter* closing span. Its opening beat is 414.8 ms, the span after click three only 348.0 ms. Even this hand-picked example narrowly fails our strict ±15% rule: the ratio is 0.839. We kept that entire date out of both evaluation panels.[1]

`hear.py` renders the observed intervals as invented low and high tones. It plays the four, then the five, then both aligned at the first click with intervals stretched 2.5 times. They were not simultaneous, and pitch is not a voice label. This is not a whale recording. No field playback.

## Original Caribbean test: what did the opening predict?

Write the first four intervals as a, b, c, d. On a completed five with a and b each 250–550 ms, larger/smaller at most 1.20 and c shorter than 0.75 of their mean h, when should click five arrive after click four? The **fixed endpoint** account predicts that a later click four must shorten the final interval so the two gaps still add to about one beat. The **proportional** account predicts d from h alone, regardless of c once the early-fourth condition holds. We also tried simply repeating c or guessing one constant. All predictions use information through click four, but scoring here conditions on completed fives; this does **not** forecast whether a fifth exists.[1][2]

Fit medians on 976 qualifying S28V FULL fives in 2005–12, then lock them. Absolute error in ms, each contributing date weighted equally (lower is better). The endpoint was the proposed mechanism; the proportional rule was a prelisted rival, not a fresh confirmation of a winner.[2]

| Panel | Fives / dates | h − c | Repeat c | 170.85 ms | 0.479535 h | 0.997113 h − c |
|---|---:|---:|---:|---:|---:|---:|
| Fit, 2005–12 | 976 / 39 | 35.79 | 23.30 | 23.57 | 16.09 | 35.89 |
| S01, other dates | 927 / 10 | 42.14 | 18.99 | 27.97 | **15.49** | 41.48 |
| S28V, 2019–20 | 878 / 33 | 47.18 | 24.72 | 27.92 | **24.46** | 47.11 |

The endpoint lost to proportional timing by 25.99 and 22.65 ms. Dropping any one date left losses of 24.20–28.17 and 21.48–23.21 ms respectively. The later proportional versus repeat difference is tiny: no claim of universal superiority. Pooled proportional errors were 14.82 and 15.30 ms, not the primary scores. A costly miss: FULL row 12559 was the only eligible early five on 2019-02-26. Actual d was 407.03 ms versus 148.45 predicted. We kept it.[2]

Could a good opening estimate just reflect the day? In a **secondary** control substitute the next qualifying call's h cyclically in source order within date, keeping d fixed. Error rose from 15.49 to 21.35 ms in S01 (10 dates better with own h, none worse), and 24.46 to 29.48 in late FULL (26 better, 2 worse, 5 ties). Gains after one date omitted: 5.06–6.19 and 4.30–5.30 ms. None of 1,999 seeded rotations per panel beat or tied the actual alignment (add-one tail .0005 each). This is a stress test, not a significance claim about independent animals. Calls of different types, roles or bouts can occupy the same date. In particular, no evidence identifies an internal clock or excludes a repertoire of whole templates.

## Was the fifth an insertion?

With the opening test alone, not selecting on c, **927/927** S01 non-seed fives ended nearer one than two additional beats; **711/927** met both ±15% and central insertion. In 2019–20, only **878/1,612** were nearer one and **658/1,612** passed both. The strict fractions averaged by date were 70.69% and 44.57%. All 4/5 comparisons are between calls, not observed insertions.[1][2]

Within a date, greedily match four vs five on both opening gaps without reuse, irrespective of role. Normalized endings within 0.15 beats: **137/169 pairs on the example date**, 10/18 on five other S01 dates and 15/34 on nine late FULL dates. Equal-date fractions in the latter two were 23.85% and 22.22% (leave-one-out 12.50–29.81% and 12.50–25.00%). In late FULL 13 successes came from 30 April 2019 alone. The original general rule misses 70% in late FULL and S01 outside the example has fewer than the required 20 pairs. Removing the FULL thinning step left the timing comparison and pair counts essentially unchanged. No evidence for a general four-to-five transformation.

## What does one voice add about the next?

S01 local roles, one view per date. At click three of B, among already-started, slow-opening annotated returns, would a fourth arrive early? This is not an experiment on whether B starts. From 1,799 rows in 120 excerpts off the example date, the eligibility flow left **78** cases on nine dates. A had an early fourth in **all 78**. B did in **77**. An always-early rule matches the apparent echo exactly. In six disagreements with B's previous mark, B followed A in five; we required ten disagreements. Lines 3181–3183 show the miss. Date-weighted Brier losses: own .0941, shared history .0670, add A .0533, shifted A **also .0533**; the rotation could change zero labels. This is a constant update, not evidence of copying. On the example date, where A varied, B followed A in just 6/23 disagreements; adding A worsened loss from .1334 to .1466.[1]

**Secondary test after seeing that failure.** At B's early fourth, can A's departure from its own expected rhythm predict B's next interval? Four exclusions, 74 forecasts, one missing fifth (line 3018), 73 scored on eight dates. Date-weighted absolute errors: B opening only 19.07 ms; repeat B gap three 17.28; **B's opening, gap three and own history 13.14**; shared recent history 15.30; same shared history plus 25% adjustment toward A's residual **15.86**. The isolated change is 15.30 → 15.86, not 13.14 → 15.86. The required 1 ms gain failed (leave-one-date-out saving −1.00 to +0.08 ms). Lines 1580–1581: adding A moved the shared forecast from 212.0 to 200.1 ms when B produced 215.4. A one-second guard retained 60 scores (17.53 → 18.44 ms). On the example date: 39 scores, 14.61 → 15.42 ms.[1]

When B's prior comparable gap was available and differed, shared history got the direction of change right in 50/64, with A 51/64, own history 49/64. The tiny direction gain did not rescue magnitude. Rotating A residuals one position within ordered role pair and excerpt changed 50/73 inputs and did slightly **better** (15.60 ms). The add-one lower tail over 1,999 random shifts was .8125. No information about independent identity, actual reception or direction of causation follows. A different response or weaker adjustment remains possible.

## Is a missing click enough?

Deleting click four from a five leaves its end time unchanged, so a duration match cannot decide. In S04 May audio we hid the annotated fourth from the detector, scanned the middle of the gap between clicks three and five, and applied the same energy test to fours and to the second gap as a sham. Results are detections of energy, not identified pulses of one whale. Other annotations in the scan or within 3 ms of the two bounding clicks were screened as specified in the plan.[3][4][5]

| Date | Hidden fourth | Sham | Candidate four | Excluded respectively |
|---|---:|---:|---:|---:|
| 20 May 2018 | 122/123 | 4/119 | no usable case | 25, 30, 1 |
| 23 May 2018 | 53/53 | 1/80 | **0/28** | 2, 10, 7 |

An equally conspicuous middle pulse is unlikely to explain every four on 23 May. The two-date support gate failed. This cannot clear faint, off-centre or masked clicks, echoes, annotation selection or the 2015 seed recording. A broader, diagnostic-only span screen flagged one of two usable fours on 20 May; do not treat every flag as an omitted click. No attribution from `Focal`, no original audio of the example used.

## Audit and limits

- The original Caribbean [plan](plan.md) `af41413a36b57f5a188c20bca3643e1554727876` before scoring; [secondary plan](fine-plan.md) `9a6c996c2e927d8216693cc391b5e31168e583c6` after seeing the binary result and proportional comparison, before residual joins. The two local plans were copied unchanged into the first PR commit, not publicly preregistered. Only the additional geographic test had a public plan before its score. The original sources were explored earlier. Caribbean panel dates are disjoint, not a guarantee of independent whales. No claims about words or a dialect.
- S01 3,840 → 3,083 after taking the largest annotation count per date (tag-name tie break); 1,284 on the example date alone. Group on full REC. Local role assignments are retrospective. An earlier mark still active at A or ambiguity in the last own start disqualifies the pair. A guard on arrivals at a recorder is not a propagation model. No movement, range, calibrated source levels or independent recipient confirmation. Coverage is selected; absence of a label is not silence.[1][10]
- FULL fit: 3,667 valid fours/fives → 3,622 after thinning. Later: 4,401 valid → 4,385. One invalid late row, all other years excluded. No matching on endings. Greedy thinning may both remove true repetitions and retain other views. S04: 27 file pairs, 586 and 172 marks, no second tags counted as new dates.[2][6]
- [Full output](results.txt) includes attrition, totals, time controls, estimates and date omissions. `check.py` rebuilds source selection, integer-time joins and forecasts separately, comparing all 142 binary and 112 fine cases including the example day. This is a second implementation of key checks, not a second annotation or an independent biological replication. `test_meter.py` checks edge cases; small synthetic fixtures never enter the estimates.
- Next decisive comparison: two independently localized callers on synchronized channels, comparable openings with **both** preceding variants within each exchange and clear evidence of arrival before the other call. Reserve new dates and compare otherwise similar B histories, including B's own pace and shared movement. Use complete audio to count missed events.

## Reproduce

Python 3.12.16; Linux or macOS with curl and uv. From this folder, set `D` to a new external input directory. Read the original terms before downloading. The input manifest pins the versions; do not substitute changed releases. Public links can change. To use existing files, skip downloading and arrange names as in the second TSV column.

```sh
D="$HOME/whale-meter-inputs"
mkdir -p "$D/may"
uv venv --python 3.12 "$D/venv"
P="$D/venv/bin/python"
uv pip install --python "$P" -r requirements.txt
while IFS="$(printf '\t')" read -r sha name url; do
  curl --proto '=https' -fsSL --retry 2 "$url" -o "$D/$name" || exit 1
done < inputs.tsv
"$P" -I test_meter.py
"$P" -I meter.py "$D" > "$D/report.txt"
diff -u results.txt "$D/report.txt"
"$P" -I check.py "$D"
"$P" -I hear.py "$D" "$D/four-five.wav"
```

Expect 56 verified files, both panel checks and `Matched joins: 142 112 fine test: 73 8`. The last command checks 8 low and 10 high attacks including the overlay. All code is original analysis; no source recordings, worksheets or dialogue tables bundled.

For the **transfer alone** only the first two manifest files and S02 are needed. Prepare the same environment and input layout, downloading only rows 1–2 of `inputs.tsv` if skipping the earlier and audio tests. For the full independent check also keep the May inputs. Then run:

```sh
curl --proto '=https' -fsSL --retry 2 'https://osf.io/download/9hwmj/?version=2' -o "$D/pacific_coda_data.csv"
"$P" -I test_transfer.py
"$P" -I transfer.py "$D" > "$D/transfer.txt"
diff -u transfer-results.txt "$D/transfer.txt"
# With all inputs:
"$P" -I check.py "$D" --transfer
```

Pacific v2 SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. Expect `Checked pacific 12 9`, `Checked test 925 10` and `Checked late 878 33`. The checker reselects cases using integer time and line exclusions, refits in milliseconds, compares every source ID and error and reconstructs equal-date means. It does not independently repeat the bootstrap or the acoustic detector.

## Credit

S01: Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, *Contextual and combinatorial structure in sperm whale vocalisations* (2024). Project CETI and Dominica Sperm Whale Project; Gero and DSWP collection and original annotation, Sharma, Gero and colleagues curation. Pinned dialogue CSV; the article is CC BY 4.0.[1][9] Zenodo lists CC BY 4.0; no separate GitHub table licence assumed.[11]

S28V: Felicia Vachon, Taylor A. Hersh, Luke Rendell, Shane Gero and Hal Whitehead, *Ocean nomads or island specialists?* (2022). DSWP and survey teams, coda catalogue and group analysis by the authors. Acoustic data v1, FULL sheet, CC BY 4.0. Used only gaps, dates and lengths.[2][6]

S04: Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, *Automatic detection and annotation of eastern Caribbean sperm whale codas* (2025). DSWP, CETI, R/V Balaena crews; Mevorach and Gero and teams for collection and annotation; Gubnitsky and Diamant for detector design, Gubnitsky for processing. Article CC BY-NC-ND 4.0; no separate data terms assumed. Haifa worksheets and audio linked only.[3][4][5]

S02: Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues, *Evidence from sperm whale clans of symbolic marking in non-human cultures* (2022). Credit the Pacific field and archive teams and the authors' compilation. [Ledger](../../SOURCES.md#s02-pacific-codas); OSF Pacific table v2, use date/year, length and listed intervals rather than duration. Separate data licence unclear; retrieve from the archive, no redistribution.[13][14]

## Sources

[1] https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv — Sharma et al. · Project CETI / DSWP, annotated dialogues
[2] https://doi.org/10.6084/m9.figshare.19732274.v1 — Vachon et al. · Caribbean acoustic data v1
[3] https://doi.org/10.1038/s41598-025-97009-z — Gubnitsky et al. 2025 · study
[4] https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K — Gubnitsky et al. · Haifa annotations
[5] https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE — Gubnitsky et al. · May audio
[6] https://github.com/DenisSergeevitch/whales2human/blob/e1355773793a4dece51afe4d57303aa318284973/SOURCES.md — whales2human · sources and data overlap
[7] https://github.com/DenisSergeevitch/whales2human/blob/e1355773793a4dece51afe4d57303aa318284973/theories/current/split-switch.md — Earlier split forecast #16
[8] https://github.com/DenisSergeevitch/whales2human/blob/e1355773793a4dece51afe4d57303aa318284973/theories/failed/hidden-fourth.md — Prior omission study #586
[9] https://doi.org/10.1038/s41467-024-47221-8 — Sharma et al. 2024 · study
[10] https://github.com/DenisSergeevitch/whales2human/blob/e1355773793a4dece51afe4d57303aa318284973/experiments/galapagos-ocean/extensions/dominica/deployments.csv — Dominica deployment date key
[11] https://zenodo.org/records/10817697 — Project CETI · data release and terms
[12] https://github.com/DenisSergeevitch/whales2human/pull/719 — T-719 · within-pair tempo scaling
[13] https://doi.org/10.1073/pnas.2201692119 — Hersh et al. 2022 · Pacific field and archive teams
[14] https://osf.io/download/9hwmj/?version=2 — S02 · Pacific coda table, version 2
