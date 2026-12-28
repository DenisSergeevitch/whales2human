# Independent replay finds frequent acceptance after removal

The [independent check](double-plan.md) verifies the [#3556 digest](../ipi-bandlimit/check.py) of [@rskvazh's #3412 table](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/full-tracks.tsv). The 122 file names map one-to-one to listed digests. All 381 blocks have consistent metadata and distinct within-block indices. Among 561 tracks there are 558 distinct four-peak profiles. One competing pair shares all four reported peaks, a post hoc check. Rounding can produce collisions. No track was dropped for this reason.

Atlantic coverage is 181 of 401 tracks in 10 contributing weeks. Pacific coverage is 51 of 160 in 14 weeks. Two directions per eligible track yield 362 and 102 queries respectively. Removal counts all decisions after hiding the reference.

| Ocean | Rule | Correct | Wrong | Removal |
|---|---|---:|---:|---:|
| Atlantic | Unique gate | 49 | 31 | 129 |
| Pacific | Unique gate | 18 | 16 | 36 |
| Atlantic | Nearest | 159 | 164 | 354 |
| Pacific | Nearest | 43 | 53 | 101 |
| Atlantic | Quality gate | 31 | 25 | 62 |
| Pacific | Quality gate | 7 | 5 | 11 |

Pooled primary precision is 67/114 (58.8%), coverage 114/464 (24.6%) and removal acceptance 165/464 (35.6%). Both oceans fail precision and removal criteria. Omitting each ocean-week gives pooled precision 53.5–60.8%, coverage 23.0–27.1% and removal acceptance 30.8–39.3%. Only track labels are tested. The table cannot verify overlapping spans, distinct callers or physical echo paths.

Run `python -IB experiments/ipi-rivals/double.py full-tracks.tsv` with Python 3.11. [The script](double.py) uses decimal comparisons and prints only aggregates. See the [parent analysis](../ipi-bandlimit/README.md) for recording provenance.
