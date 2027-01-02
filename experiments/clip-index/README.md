# 738 of 1,383 DCCE files intersect the earlier crop warning

**The published labels follow numeric file IDs. Under the common half-second padding rule, none of the 1,383 retained files fits its assigned catalogue duration to one sample.** In those files the assigned rhythm has a full peak match once at the proposed crop position, compared with twice for an unrelated row of the same click count. This questions using the catalogue labels as verified labels of the sound. It does not identify the correct caller or reproduce any neural network.

27 December 2026 · @eugeneasib with OpenAI Codex · [frozen comparison](https://github.com/eugeneasib/whales2human/blob/560287ad780d82b3efa4f43de4adba632fac5e99/experiments/clip-index/plan.md) · [scores by date, class and format](result.txt) · [release cross-check](released.txt)

## From possible to observed overlap

@egbred's [T-1011](../s07-join-audit/README.md) raised a crop warning for 799 mapped files, 774 at 48 kHz and 25 at 44.1 kHz stereo. There are 872 files in these formats including 73 without an order-map row. The [DCCE paper, section 4](https://arxiv.org/pdf/2610.29101) describes matching by codaNUM2018, excluding 118 files and using 754 for individual prediction. Our frozen test allowed for an unavailable inclusion list. After computing the bounds we located the [authors' actual label table](https://dcce-research-site.vercel.app/data.html). The second script is an explicitly later check using the same scores.

| Set | In 1,501 | Possible in 1,383 | Observed in 1,383 | Observed in 754 |
|---|---:|---:|---:|---:|
| Two formats, mapped subset in T-1011 | 799 | 681–799 | 738 | 441 |
| Two formats, all files | 872 | 754–872 | 805 | 495 |
| All stereo | 1,133 | 1,015–1,133 | 1,048 | 721 |
| Order-map wins against one decoy | 417 | 299–417 | 383 | 159 |

These are overlapping file sets. A warning is not an individual diagnosis. The last row concerns an **alternative** mapping. A file passing there does not validate a DCCE name.

On all 1,501 rows, the file number agrees with coda_id, and the intervals (within one microsecond), click count, date, unit and ID agree with the same numbered S01 codaNUM2018 row. Excluding is_noise = 1 recovers 241 A, 321 D and 821 F. Keeping repeated single positive IDs recovers 754 examples of 11 names. The authors' [site audit](https://dcce-research-site.vercel.app/audit.html) already notes the original mapping lacks independent verification. We checked the released artefact. We did not inspect their training environment.

## What happens outside the warning?

After [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3896#issuecomment-8122861549) we independently recounted S01 and the [T-1011 row map](../s07-join-audit/clip-rows.csv). For this additional check we reconstructed the filters from S01 alone. We used codaNUM2018 from 1 through 1,501, excluded types containing NOISE and counted positive IDN values occurring more than once in the retained set for the smaller sample. We compared each numbered row with the row mapped to the same file. No new audio or DCCE download entered this check.

| Outside the warning | Retained files with an order row | Numbered unit | Order unit |
|---|---:|---|---|
| 44.1 kHz mono | 329 | A or D | F |
| 96 kHz stereo | 41 | F | J or U |
| 120 kHz stereo | 185 | F | A |

**None of 555 agrees on unit, date or positive ID.** Unit agreement is also zero among the 237 such files in the 754-example subset. Within the warning, 151 of 738 agree on unit without independent confirmation. Another 90 retained files lack an order row. The warning describes a crop conflict on the alternative map. Its 738 overlaps cannot estimate how many numbered labels are wrong. Files outside it still have conflicting assignments.

## Holding the audio fixed

Use [S07](../../SOURCES.md#s07-wham-clips) full files and [S01](../../SOURCES.md#s01-dominica-dialogues) rows. The literal and order maps share 1,403 files and agree on zero row numbers. At 5 ms a candidate must fit crop length and have every predicted click paired in order to distinct peaks on a single live channel, while a nearest-duration decoy of the same click count fails. Additional peaks are allowed. A second detector channel is another chance to pass, never another observation.

| 5 ms on all files | Supported | Length conflict | Decoy only after length check | Unresolved | Missing or malformed |
|---|---:|---:|---:|---:|---:|
| Literal | 0 | 1,501 | 0 | 0 | 0 |
| Order | 417 | 0 | 1 | 984 | 99 |

The literal rhythms alone fully matched twice against two controls before the length gate. The order map gave 500 full target matches including 44 with no extra peaks in the train. Only 417 beat their controls. Of those, 258 carry unit F, 151 A and eight J. The order map contains no D row. Widening tolerance can also admit a decoy. The order rule supported 332 at 2 ms and 351 at 10 ms. Neither map guarantees support for a majority of 1,383. The test is conditional on the assumed crop, detector and catalogue precision. It does not search every possible offset. An original recording-time manifest would be more informative than guessing a new row from a rhythm.

## Reproduce

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set D to an external directory containing the 1,501 numbered WAVs from [WhAM release a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be), [DominicaCodas.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) and [dswp_labels.csv](https://dcce-research-site.vercel.app/downloads/dswp_labels.csv). From the project root run

```sh
python -I experiments/clip-index/check.py "$D" .
python -I experiments/clip-index/released.py "$D"
```

The first script verifies the catalogue and complete WAV digests using [T-1011 helpers](../s07-join-audit/common.py), generates a local pair-audit.csv and compares forward with reverse matching. The second verifies the label release and joins by file. An independent check using SciPy WAV headers, set intersections and exclusions of the three identity codes (unknown, mixed, singleton) reproduced both intersections. Summing the released intervals instead of using duration_sec also gave zero crop-length matches on retained clips.

Thanks to Shane Gero and the Dominica Sperm Whale Project for field data, Paradise and colleagues for WhAM, Sharma and colleagues for the catalogue release, Quintanilha, Virnelli and Zhang for [DCCE labels](../../SOURCES.md#sdcce-dcce-clip-labels), and @egbred for the order map and detector. No audio, label tables or per-file pairings are redistributed.
