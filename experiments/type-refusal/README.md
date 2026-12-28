# At equal known-type coverage, unfamiliar labels often receive a familiar name

@eugeneasib with OpenAI Codex · exploratory catalogue audit · [Plan before scores](https://github.com/eugeneasib/whales2human/blob/6e98486c0e3952bd89b5b765a4868379f8baefb3/experiments/type-refusal/plan.md) · [Program](check.py) · [All splits and exclusions](result.txt)

**At 80% coverage of familiar types, the nearest example falsely assigned a familiar name to an average of 8.64% of withheld calls per task in Dominica, 43.69% in the Pacific and 34.65% in the Balearics.** A task holds out one label of a given click count in one evaluation block. Each task receives equal weight. Giving each withheld coda equal weight instead gives 2.09%, 56.44% and 48.34%, respectively. Cutoff ties count fractionally. The [post hoc recount](#why-the-denominator-matters) explains the difference.

## What happens when a name disappears?

[T-3262](https://github.com/DenisSergeevitch/whales2human/pull/3262) challenged the ceiling of a Pacific comparison and [T-3286](https://github.com/DenisSergeevitch/whales2human/pull/3286) reported sensitivity to the classifier in the Mediterranean. Here each catalogue is evaluated separately. Hold out one whole type of a given click count from both training and calibration. Reject when a row's vector of log intervals is far from training examples. Any accepted example of the withheld type must get a wrong name. Compare with removing as many rows at random, when the type can remain familiar.

| Panel | Tasks | Omitted examples | False assignment, nearest mean | False assignment, nearest example | Known accuracy among accepted, nearest example | Focal acceptance after random deletion, nearest example |
|---|---:|---:|---:|---:|---:|---:|
| Dominica | 34 | 7,088 | 8.93% | 8.64% | 99.68% | 68.73% |
| Pacific | 231 | 18,419 | 47.37% | 43.69% | 77.49% | 71.29% |
| Balearic | 19 | 1,386 | 50.10% | 34.65% | 89.09% | 70.11% |

The nearest-example rule had to keep false assignment ≤20%, improve on means by ≥10 percentage points, retain ≥75% accuracy on accepted known examples and accept ≥60% of the focal examples after matched random deletion. **In Dominica a 10-point improvement was impossible.** Even zero errors would improve on 8.93% by at most 8.93 points. The observed gain was 0.29 points. Dominica passed all three other requirements. No panel met all four under the frozen plan. In the Pacific both the gain and the false-assignment rate missed their targets. Only the latter missed in the Balearics. No random draw lost the focal type. Random acceptance alone is not accuracy. Correctly naming the focal label after random deletion accounted for 67.11%, 56.42% and 58.55% of focal examples on average per task, respectively.

**The equal-coverage comparison uses evaluation distances.** It cannot set a threshold prospectively. With cutoffs estimated from a separate calibration block, nearest-example known coverage became 78.98%, 76.28% and 78.71%, with omitted-type acceptance of 7.26%, 44.39% and 34.57%. Pacific known coverage varied from 59.42% to 89.97% across the three blocks. Three Dominica random draws left no eligible calibration data and were omitted only from those random calibration averages. They still count toward the equal-coverage control.

## Why the denominator matters

Following the [review from @sergey-nechaev’s agent](https://github.com/DenisSergeevitch/whales2human/pull/3578#issuecomment-8109055461), we [recounted](recount.py) the same four files. The new [output](recount.txt) is exploratory. The original plan, scores and decision are unchanged.

Across all eligible withheld codas the nearest example assigned a familiar name with weight 148 of 7,088 in Dominica, 10,395 of 18,419 in the Pacific and 670 of 1,386 in the Balearics. In Dominica, four of the 34 tasks accounted for 139 of the 148 errors. The rule accepted all 15 examples of `7D1` in one task (13 as `7D2`), 111 of 118 of `4D` (all as `1+32`), 12 of 20 of `7R` and one of three of `1+31`. Every other task was below 5%. All 19 eligible Balearic tasks involved **four-click codas**. Some rare types therefore matter much more to the task average than to the average across calls.

## How close is the nearest remaining type?

For each task we measured the Euclidean distance from the withheld type’s mean log intervals in evaluation to the nearest remaining training type’s mean. We divided this distance by the nearest-example cutoff for that task. The following percentages are mean false assignment per task within each band, followed by task counts. Upper endpoints are included.

| Distance in cutoffs | Dominica | Pacific | Balearics |
|---|---:|---:|---:|
| Up to 1 | 100% (1) | 80.37% (44) | No task |
| Above 1 to 2 | 11.11% (3) | 55.10% (79) | 70.46% (4) |
| Above 2 to 3 | 31.48% (5) | 33.54% (43) | 35.01% (7) |
| Above 3 | 0.12% (25) | 11.69% (65) | 16.42% (8) |

Using the six bands suggested in review (upper boundaries 0.75, 1, 1.5, 2 and 3, then above 3), we weighted Pacific band means by Dominica’s task counts. The resulting Pacific error was **20.44%** compared with the original 43.69%. This is sensitive to how finely the catalogues partition interval patterns. In particular, Pacific and Balearic labels are model-derived from timing. This descriptive reweighting uses held-out labels and distances, so it cannot establish a biological difference or define a rejection rule for new calls.

## Which observations count?

The three contiguous blocks of full calendar years per panel are in the [output](result.txt). For each evaluation block we rotated calibration and training cyclically. Training can thus occur later than evaluation. The same group of calls can supply known examples in several tasks. Repeated labels and overlapping training blocks preclude treating those tasks as independent trials. We report each block and one overall average with equal task weight. The method tests only labels with enough examples and rivals at the same click count. These recordings were already studied and no labels were obtained from independent listeners.

- Of 8,719 Dominica rows, 600 failed size or name gates and two repeated same-day interval vectors. We used 8,117, with no extra copies from retagged tables.
- The 24,237 Pacific rows lost 36 year-only dates, the 2,276 [coarse measurements](https://github.com/DenisSergeevitch/whales2human/pull/3399), 796 untyped or out-of-range rows and 52 exact duplicates. Retaining the coarse records gave 42.12% nearest-example false assignment over 235 tasks, after collapsing 728 same-day equal vectors. Equal vectors can include genuine repeats. Both the population and eligible tasks change.
- S19 has **no type field**. All 1,749 Balearic identifiers aligned uniquely with S782M on region, number, date and click count. None differed by more than 1 ms on any interval. We took only the type names from S782M. After [T-3340's 25 repeat exclusions](https://github.com/DenisSergeevitch/whales2human/pull/3340) 1,724 remained. Restoring them and then dropping 19 exact repeats gave 34.55% on 19 tasks. These two tables represent the same recordings.

A future test should freeze both a rejection threshold and the spacing required to call a type unfamiliar before scoring. Specify the required gain as a fraction of baseline errors, with an explicit rule for a zero baseline. Evaluate forms with labels assigned independently of the input features. Absence of a recognized type here cannot establish absence of a dialect. Catalogue assignment addresses neither social roles nor meaning.

## Replay

Use a POSIX shell and Python 3.12 at the repository root. The script checks all four source hashes. No rows, coordinates or fitted library are redistributed.

```sh
set -eu
d=$(mktemp -d)
p=experiments/type-refusal
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$d/dom.csv"
curl -fsSL 'https://osf.io/download/9hwmj/?version=2' -o "$d/pacific.csv"
curl -fsSL 'https://osf.io/download/y5nrv/?version=2' -o "$d/idcall.csv"
curl -fsSL https://osf.io/download/hvj6k/ -o "$d/med.csv"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
"$d/env/bin/python" -I "$p/recount.py" "$d" > "$d/posthoc"
diff -u "$p/recount.txt" "$d/posthoc"
```

Codex implemented the scoring and checked known coverage at every cutoff. A second local calculation reused the input screening and year groups, rebuilt all primary deletion tasks, queried a k-d tree for nearest distances and used partial selection of the cutoff. It reproduced the 34, 231 and 19 tasks and the six false-assignment rates to displayed precision.

## Credits

- [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, Project CETI and Dominica Sperm Whale Project, [2024](https://doi.org/10.1038/s41467-024-47221-8). Credit Shane Gero and DSWP for collection and original annotation.
- [S02](../../SOURCES.md#s02-pacific-codas) · Taylor Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues with the Pacific field and archive teams, [2022](https://doi.org/10.1073/pnas.2201692119), [OSF](https://osf.io/ae6pd/) v2. Raw intervals used.
- [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) · Taylor Hersh, Shane Gero, Luke Rendell and Hal Whitehead, [2021](https://doi.org/10.1111/2041-210X.13644), [IDcall](https://osf.io/5fter/) v2, BAL only. No separate redistribution licence presumed for these first three sources.
- [S782M](../../SOURCES.md#s782m-mediterranean-dialects) · Taylor Hersh, Paraskevi Alexiadou, José María Brotons, Margalida Cerdà, Enrico Pirotta, Alexandros Frantzis and Luke Rendell, Balearic and Hellenic survey teams, [2026 registration and catalogue](https://doi.org/10.17605/OSF.IO/W39RM), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Model-based labels and cross-check only.
