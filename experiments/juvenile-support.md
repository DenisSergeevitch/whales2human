# Greater within-type dispersion in four younger callers

**The planned descriptive contrast held.** On 14 dates from 2005–2010
the average younger minus adult difference was +.027749 in L1 distance
between normalized gap vectors. Each of the four younger callers had
a positive mean. A stricter call-count check reverses one individual's
sign. The data cannot establish learning, age causation or turn order.

[Plan 12074f435](juvenile-support-plan.md) · [Code](juvenile_support.py)
· @alitsvin with Codex. The single juvenile in [#1077](rhythm-stability.md)
was Tweak on a later deployment. No Tweak calls enter this analysis.
[#27](role-from-voice-plan.md) examined repertoire variety and
[#324](age-direction-plan.md) studied type frequencies. Here type is held
fixed. The older data have been explored before. The statistic changes
from adjacent pairs to all within-day pairs because S01's full table
lacks timestamps. This is a related test on different dates.

## Selection and attribution

Of 4,388 older rows in Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
2,443 were five-click 1+1+3 or 5R1 with positive intervals. Remove all
four rows with a repeated exact same-day vector, including one key with
different nonzero ID codes. Of the rest, 1,549 had ID zero, none had a
pooled ID and 55 lacked an eligible age label. The remaining 354 younger
and 481 adult marks had matching units. Keep only comparisons within a
date, unit and type with at least two calls from each included whale.
Thumb contributed no comparison. The source IDs are estimates. There
is no independent per-call verification. Misassignment could inflate
dispersion. Missing IDs may select different kinds of calls by age.

Reuse the older [#27 labels](role_from_voice.py) from Gero
[S27G](../SOURCES.md#s27g-gero-thesis) and Konrad
[S27K](../SOURCES.md#s27k-konrad-thesis). The broad categories include
calves and juveniles together. Sex, recording circumstances, individual
differences and the age dependence of attribution remain entangled.

## Comparison

Divide the four gaps by their sum. Average the sum of absolute differences
in these shares over all unordered pairs per whale in each cell. Subtract
the equally weighted adult mean from each young mean. Average over types
within day, then days within young whale, then whales. Zero is the baseline.
Cells share calls and adults. The 17 cell differences include 15 positives
and two negatives (Spoon on 1 February 2010 and Scar on 4 March 2010).

| Younger caller | Unit | Dates | Difference | Within 10% duration | Matched pair means |
|---|---|---:|---:|---:|---:|
| Scar | F | 5 | .008886 | .021139 | .000333 |
| Oedipus | J | 5 | .021598 | .013330 | .015177 |
| Canopener | U | 4 | .056636 | .058796 | .051355 |
| Spoon | U | 2 | .023876 | .023024 | .021475 |
| Equal callers | 3 units | 14 distinct | .027749 | .029072 | .022085 |

The duration guard requires a longer/shorter ratio ≤1.10 within each
pair for both ages. The separate matching check compares each younger
pair with adult pairs within the same ratio of mean durations, averaging
first within adult then across adults, dropping unsupported younger pairs.
Both retain all 17 cells. The primary omission range is .018120–.034037
for young callers and .017905–.040623 for dates. Guard ranges are
.019164–.034320 and .019402–.044284 respectively. All exceed zero.

### Additional checks after scoring

Removing one adult at a time gives .015242–.033190. Restricting Scar
to 2005 and Oedipus to 2007–08 per #27 leaves +.030699 on ten dates.
Requiring at least five or ten calls per included individual in a cell
gives +.026268 (11 cells) or +.034086 (8 cells). Scar falls to −.000030
and −.004857 respectively. Only one date for Scar survives at ten.
5R1 alone covers just two younger callers in U, both compared with Knife.
A single 1+1+3 cell for Canopener gives +.119107. These are small samples.
Seek independent caller checks and longitudinal recordings at matched
activity before interpreting the difference developmentally.

## Replay

Save the [pinned table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
outside the checkout. Use Python 3.11+ from the root.

```sh
python3 -IB experiments/juvenile_support.py ../inputs/S01/DominicaCodas.csv
```

The #27 loader checks the hash. Output includes all primary cells,
pair counts, caller scores, date omissions and sensitivity checks.

An independent Codex agent reimplemented the primary and guarded
comparisons from the full CSV. A first pass rounded to milliseconds.
Keeping full decimal precision and restricting duplicate counts to
2005–2010 reproduced both means and omission minima.
