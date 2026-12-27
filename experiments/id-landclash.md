# Every continuing pair of alternatives shares some AMAR384 marks

[Plan](id-landclash-plan.md) · [Code](id_landclash.py) · [Daily totals](id-landclash.csv)

Of 145 early links for 71 queries, 110 persist at their own frozen
lags. For 44 queries at least two links persist, giving 50 unordered
comparisons over eight dates. **All 50 share at least one 384 mark in
each half.** The comparison uses those same 50 pairs in both halves.
Selection requires late matches, so the two halves do not independently
estimate changes over time.

| On continuing pairs | Early 30 s | Later 30 s |
|---|---:|---:|
| Shared 384 marks / union, summed over pairs | 865/1,844 (46.9%) | 603/1,580 (38.2%) |
| Shared / first side, then second side | 55.9%, 74.5% | 47.0%, 67.1% |
| At least six exclusive 384 marks each | 18/50 | 16/50 |
| At least six direct matches between 705 groups | 49/50 | 45/50 |
| Both six-mark conditions | 17/50 | 12/50 |
| Shared 384 marks with consistent 705 times | 858/865 | 588/603 |

In the second half 16 of 44 queries have a pair with six exclusive
marks each. Forty have a pair with six direct matches and 12 have a
pair meeting both conditions. On 2 November alone there are 20 of
50 comparisons. The first and second sides follow 705 group extraction
order. A mark exclusive against one rival may be shared with another.

The [fixed-delay test](id-landlag-plan.md) uses 384 minus 705 time.
Subtracting the first fitted lag from the second predicts first minus
second 705 time. Two residuals within ±15 ms permit a difference of up
to 30 ms. The direct ±15 ms check is therefore stricter, although it
reuses the same marks. It compares all 705 marks on the two axes.
The last table row restricts to 705 marks matched to the same 384 mark.
No physical direct arrival is implied. Delayed copies, duplicate groups,
similar rhythms and separate emitters are not resolved here.

## Replay

Use the [four BLE inputs](id-bandnull-approach.md#reproduction) and
the same environment as [the late assignment audit](id-landholdtime.md).
The script reconstructs selection before using any later data. If
`fork.json` exists in the input directory, it verifies all query keys,
rival indices, lags and early and late counts against that independent
roster. All 71 queries and 145 alternatives agreed.

```sh
python3 -IB experiments/id_landclash.py "$INPUTS"
```

In the CSV, share, separate, direct and both count pairs meeting
each condition. The any columns count queries with such a pair.
Direct_marks counts all pairwise matches on 705 and consistent counts
the subset supported by the same 384 mark.
