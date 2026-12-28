# Two vetoed matches have sole later timing support

[Post hoc plan](id-landbackfresh-plan.md). Of the 60 correct one-way
matches in the early 102 queries, five failed the return check.
All five had enough later detections. In **two of five** the reference
was the only B group linked by later click timing. Among kept matches
28/55 linked (28/45 usable, 26 sole). Seven lacked enough A clicks and
three more lacked enough B clicks.

| Loss date | Lost linked / usable | Kept linked / usable |
|---|---:|---:|
| Oct 30 | 0/2 | 8/9 |
| Nov 2 | 1/2 | 9/16 |
| Nov 4 | 1/1 | 2/2 |

The [script](id_landbackfresh.py) maps B back by inverse rotation and
reproduces the [veto losses](id-landback.csv). Pooled counts recover
the existing [timing replay](id-landholdtime.csv) of 50 usable, 30 linked
and 28 sole. The veto can discard a pair with continuing timing support.
Three dates of losses cannot establish a stable difference. The next
30 seconds reuse the initial axes. Missing links may reflect movement
or detection and even a sole link cannot establish source identity.

Use the [replay inputs](id-landholdtime.md) and run from repository root
with DuckDB and NumPy installed. Output contains day aggregates only.

```sh
python -B experiments/id_landbackfresh.py INPUT_DIRECTORY
```
