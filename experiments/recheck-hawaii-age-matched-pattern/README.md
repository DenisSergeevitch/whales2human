# Replay the Hawaiian age-matched reference comparison

[Report](../../theories/current/hawaii-age-matched-pattern.md) · [Frozen plan and SHA-256 input digests](plan.md)

Run from the repository root with Git, Python 3.11+ and the pinned repository revision available locally. Both scripts read only the three published S08 Git blobs named in the plan and verify their contents before scoring. There are no manual input or alignment steps.

```sh
python -I experiments/recheck-hawaii-age-matched-pattern/score.py 8d2b836245a5619f098f2ba48526efda2dee8cf8
python -I experiments/recheck-hawaii-age-matched-pattern/check.py 8d2b836245a5619f098f2ba48526efda2dee8cf8
```

The scorer prints field coverage, pooled and equal-field scores, field omissions and every matched query's reference IDs, pulse errors, pattern distances and credits. The SQLite implementation enumerates the references independently and interpolates the pattern with rational click-index knots. Its counts and verdict agree, as does the SHA-256 of the sorted case tuples (triple IDs, field, encounter, start tick, flags and equal-count status, pulse errors and three choices).

| Replayed item | Expected |
| --- | --- |
| Frozen parent eligibility | 72 of 371 retained runs with both equally recent references, absolute pulse matches 50 near and 1 far |
| Pattern favors far | 23/30 pulse and 16/30 recency across 23 reference pairs and two fields |
| Pattern favors far, all counts equal | 2/3 pulse and 1/3 recency, each 1/2 on the earliest query per pair |
| Omit 19 July | One primary query, 1/1 pulse and 0/1 recency |
| Verdict | INSUFFICIENT FIELD COVERAGE |
| Case audit SHA-256 | `a6e9eaa1a05210ac39257fc8eeaad5c5ef28031c0ba4dfd6d2898ed4dbe70185` |
