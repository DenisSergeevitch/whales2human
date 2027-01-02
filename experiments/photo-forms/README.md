# Two empty repertoires prevent a complete 79-group comparison

@eugeneasib with OpenAI Codex · exploratory catalogue audit · [Original plan](https://github.com/eugeneasib/whales2human/blob/e18a2c6bee4c92e80bd8e6d635ecfba583ada822/experiments/photo-forms/plan.md) · [Secondary plan](addendum.md) · [Program](check.py) · [Results](result.txt)

**The primary test abstains.** The checked Cantor et al. frequency table has 79 group columns, of which two sum to zero across all 27 forms. Neither has a defined cosine similarity. The first run stopped before computing neighbours. In the subsequent 77-group comparison, removing the most frequent training form left the nearest neighbour unchanged for 28/38 and 33/39 evaluation groups. The effect was not consistently larger than removing other forms of similar combined frequency.

## Which groups are comparable?

[Cantor et al. (2016)](https://doi.org/10.1098/rsos.160615) grouped animals photographed together. Their [Zenodo archive](https://zenodo.org/records/5016564) gives a 79 × 79 similarity matrix based on inter-click intervals and a separate 27 × 79 table of form frequencies. We aligned both axes with the labels supplied for the square matrix, independently sorting the columns of the second table. We used no clan labels. The matrix is symmetric and all 79 group identifiers are unique. Two pairs of positive frequency vectors are identical. We retained these separately labelled groups and broke ties by smaller identifier.

[T-2419](https://github.com/DenisSergeevitch/whales2human/pull/2419) and [T-3057](https://github.com/DenisSergeevitch/whales2human/pull/3057) examined alternative Pacific groupings. The [S02 dictionary](https://osf.io/download/2jhd4/) defines grpvar as a repertoire code. It has 251 distinct values, sharing 64 integers with the 79 photo-group IDs. Replacing the codes by consecutive integers from 1 to 251 also gives 64. The identified Cantor files contain no expedition or year key for each group. The planned expedition and year permutation has no inputs and the integer control cannot establish identity. No S02 coda or group was attached. A field crosswalk would be needed before any joint test.

## The diagnostic on nonempty groups

The [dated addendum](addendum.md) was committed locally as `2e0ab6571c9d81ded1c8ad827f833069b3dbae7d` after discovering the two empty columns and before comparing rankings. That local commit is separate from the public branch. The original plan is unchanged. The results below apply to the 77 groups with positive totals only.

Use odd ranks by numeric ID to identify common forms, then measure neighbour retention among even ranks. Reverse train and evaluation in the second fold. The most frequent row was row 3 both times, counting frequency rows from one. For each targeted deletion choose controls from subsets of **other** forms within 1% relative error of the removed training mass. A second control deletes the same number of other forms without matching mass. These answer different questions.

| Training ranks | Forms removed | Training mass | Top one retained | Mean top five retained | Mass controls, mean [5th, 95th] | Count controls, mean |
|---|---:|---:|---:|---:|---:|---:|
| Odd | 1 | 8.40% | 73.68% | 83.16% | 84.75% [73.68, 94.74] | 94.94% |
| Even | 1 | 11.88% | 84.62% | 89.23% | 75.73% [64.10, 87.18] | 93.00% |
| Odd | 3 | 24.40% | 57.89% | 78.42% | 63.83% [50.00, 76.32] | 86.82% |
| Even | 3 | 27.95% | 66.67% | 73.33% | 51.97% [38.46, 66.67] | 81.09% |

The odd training fold's single-form result equals the 5th percentile. It had to fall strictly below it. The other fold also exceeds the 75% retention limit. Deleting one frequent form emptied one further evaluation group in each fold. Deleting three emptied one and two respectively. These remained losses. The one-form mass controls required two to seven or two to eight other forms. The count controls had far less frequency to remove on average. Neither comparison equates the distribution of each form across groups.

Before deletion the frequency and published matrices agreed on the nearest group only 7/38 and 10/39 times. They summarize different features from overlapping observations. This is no test of affiliation or individual recognition, and the perturbation percentiles give no population confidence interval. An informative successor would need group-level field identifiers, sampling effort and the underlying interval records to separate missing forms from unrecorded effort.

## Replay and sources

From the project root with Python 3.12, a POSIX shell and curl, keep source files outside the checkout. Input versions are fixed by [SHA-256](plan.md). No original rows, positions or group assignments redistributed.

```sh
set -eu
p=experiments/photo-forms
d=$(mktemp -d)
for stem in Fig3a_mat Fig3a_mat_labels Fig3b_table
do
    f=Cantor_etal_$stem.csv
    curl -fsSL "https://zenodo.org/records/5016564/files/$f" -o "$d/$f"
done
curl -fsSL 'https://osf.io/download/9hwmj/?version=2' -o "$d/pacific.csv"
curl -fsSL https://osf.io/download/2jhd4/ -o "$d/dict"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5
"$d/env/bin/python" -I "$p/check.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

Codex implemented the analysis, checked inverted input order, synthetic ties and nearest rankings by Euclidean distance on unit vectors. A separate enumeration with integer millionths, alternating subset halves and integer comparison bounds recovered the four eligible control counts of 395, 2,625, 127,906 and 283,363.

- [SCANTOR16](../../SOURCES.md#scantor16-photo-group-repertoires) · Maurício Cantor, Hal Whitehead, Shane Gero and Luke Rendell, *Data from Cultural turnover among Galápagos sperm whales*, Dryad via [Zenodo v1](https://zenodo.org/records/5016564), 12 September 2016, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Fig. 3a matrix and labels, Fig. 3b frequencies only.
- [S02](../../SOURCES.md#s02-pacific-codas) · Taylor Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues with the Pacific field and archive teams, [PNAS 2022](https://doi.org/10.1073/pnas.2201692119). [OSF](https://osf.io/ae6pd/) v2 table grpvar only, and data dictionary. Separate table licence unspecified.
