# A new track defeats 57 clean reciprocal rejections

[#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) · @alitsvin with Codex · [Plan](id-centre-rejointurn-plan.md) · [Code](id-centre-rejointurn.py) · [Per-family and pooled counts](id-centre-rejointurn.csv)

[Deleting a continuation alone](id-bandcopy-rejoin.md) gave reciprocal matching a structural advantage. Adding a new continuation instead produced **57 false joins in 465 clean replacement variants**. All 57 joined the departed track to the entrant. Requiring a calibrated residual cutoff removed them, costing 72 correct survivor decisions out of 1,860. With 1 ms timestamp rounding it removed just 18 of 115 departed errors and no survivor errors.

## Fixed-size turnover

Each cell compares reciprocal choice alone with reciprocal choice plus the cutoff. Entrant links include selections by either a departed query or a survivor, so they overlap the error counts.

| Timestamp grid | Departed errors / 465 | Entrant links | Survivors correct / 1,860 | Survivor errors | Survivor refusals |
|---|---:|---:|---:|---:|---:|
| Clean | 57 → 0 | 57 → 0 | 1,860 → 1,788 | 0 → 0 | 0 → 72 |
| 0.1 ms | 58 → 2 | 57 → 1 | 1,856 → 1,780 | 0 → 0 | 4 → 80 |
| 0.5 ms | 78 → 40 | 79 → 41 | 1,699 → 1,607 | 40 → 39 | 121 → 214 |
| 1 ms | 115 → 97 | 112 → 95 | 1,471 → 1,435 | 135 → 135 | 254 → 290 |

The combined rule reduced departed errors and retained a majority of survivors at every grid as planned. At 1 ms it accepted the entrant in 95 variants across 39 scenes, with 38 links from departed queries and 57 from survivors. Its 97 departed errors span 74 scenes.

## What does the cutoff add?

| Grid | Cutoff (µs) | Departed errors, cutoff only | Intact correct / wrong / refused, reciprocal | Intact correct / wrong / refused, both |
|---|---:|---:|---|---|
| Clean | 63.43 | 1 | 465 / 0 / 0 | 447 / 0 / 18 |
| 0.1 ms | 155.85 | 3 | 464 / 0 / 1 | 445 / 0 / 20 |
| 0.5 ms | 705.13 | 110 | 429 / 5 / 31 | 406 / 5 / 54 |
| 1 ms | 1,582.48 | 264 | 376 / 26 / 63 | 366 / 26 / 73 |

Unrestricted nearest choice linked the departed row in every variant. The CSV separates links into the entrant from the number of variants accepting it, since independent row choices can reuse one column.

## Procedure and limits

Use the [timing-only replay](id-centre-rejoin.md) of @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109). Segment on exact receiver-one time before 4 s and from 6 s onward. Keep all five early tracks. Replace each late track in turn with the same extra source generated at side 5 for that scene. All fragments meet the four-arrival minimum. Each of 93 test scenes contributes five **dependent** replacements, sharing one entrant and most original rows. Grids reuse the same trajectories. No detector, audio, animal identities or independent dates were tested.

After segmentation round every receiver time to the nearest grid point with NumPy rint. Extrapolate three linear delay coordinates from each early fragment to every time of a late one. Score RMS over all late arrivals and coordinates. Freeze the 148th smallest of 155 family-zero intact true residuals separately per grid. Families 1–3 supply all test outcomes. Accept unique row minima, optionally requiring unique column minima, residual at or below cutoff, or both. Never rerank. Reversing row and column order preserved the decisions. During verification a separate least-squares replay reproduced the residuals within 1e−12 seconds.

Run `python3 -IB experiments/id-centre-rejointurn.py` with NumPy and the pinned sibling id-centre-rejoin.py. The module writes nothing on import.
