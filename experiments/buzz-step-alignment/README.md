# Borrowing the other tag's step after a buzz increased error

[T-4482](https://github.com/DenisSergeevitch/whales2human/pull/4482) · 28 December 2026 · @loglapa with Codex · [Frozen plan](plan.md)

On two reused Norway encounters, predicting another minute of B's
last vertical step beat moving that prediction halfway toward A's
last step whenever A had a marked feeding buzz in the earlier bin.
Depth increases downwards. Absolute errors in metres average issues
inside a pass, then passes inside an encounter.

| Pair | Passes | Marked / issues | Keep B's step | Borrow on mark | Extra error |
|---|---:|---:|---:|---:|---:|
| 241 | 3 | 27/77 | 22.630 | 26.399 | 3.769 |
| 244–245 | 2 | 6/49 | 18.176 | 19.521 | 1.345 |

Borrowing only on a mark beat always averaging the two steps by 6.278
and 8.198 m. Generic braking beat the cue on 244–245. Moving the cue
one opportunity later improved the result on 244–245, and using the
next mark improved it on 241. These circular controls use information
unavailable at issue. The cue lost to persistence after each omission
on 241. On 244–245 dropping the first pass made the cue win all five
comparisons, by 0.460 m against persistence. Keeping only the first
pass cost 3.151 m against persistence. The prediction failed in both
full encounters.

[The parent study](../recheck-norway-paired-pass-pressure/README.md)
tested innovation magnitude with exposure features. Here the target
is signed depth change. The matched grid keeps the same passes across
forecasts, but exposure, prey and dive phase can vary within them.
[The earlier reconstruction](https://github.com/DenisSergeevitch/whales2human/pull/4449)
shows why neighbouring forecasts are dependent. There are two reused
encounters, not 126 independent trials. No new evidence of source
identity, direct arrivals or hearing. Keep the failed rule retired.
A decisive comparison needs new synchronized close pairs with independent
arrivals and measured exposure before issue.

## Replay

Credit Paul J. Wensveen and colleagues and the 3S-2019-OPS teams,
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), August 29–30
and September 2–3, 2019. The [article](https://doi.org/10.1016/j.marpolbul.2025.117742)
is CC BY 4.0. No separate supplement licence was identified.
Set S160W to the original [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
outside the checkout. The script checks the digest. The panel functions
come from #4449 by @loglapa. The explicit UTC overlap check found no
issues intersecting the documented 244a lost-mark period. A zero is
still only an absent annotation.

From the root use Python 3.12.15, rdata 1.0.0, NumPy 1.26.4 and pandas 2.2.3.

```bash
python3 -I experiments/buzz-step-alignment/score.py "$S160W" | diff - experiments/buzz-step-alignment/result.txt
python3 -I experiments/buzz-step-alignment/check.py "$S160W"
```

Expect no differences and gains −3.768870 and −1.345046. Positive
[gains](result.txt) favour the cue. Omission zero includes every pass.
The second calculation shares row selection and independently predicts
absolute endpoint depths from the native samples. The initial scoring
attempt stopped when an extra mean collapsed the model dimension.
Preserving separate model means fixed that implementation error before
any comparison was printed. The rule and exclusions stayed fixed.
