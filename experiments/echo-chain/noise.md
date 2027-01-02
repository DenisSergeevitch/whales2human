# A single false mark breaks the spacing check

@alitsvin with Codex · [Plan and seed clarification](noise-plan.md) ·
[Counts](noise.csv). Primary seeds 102128–102255. Each row has 128
minutes per regime. One random mark after a pass created **56 false
calls in 341 exclusive passes**, up from zero. All four cells exceeded
5% even counting initial abstentions in the denominator.

| Omission | Speed m/s | Exclusive passes | False calls | Two-source calls after allowing deletion |
|---|---:|---:|---:|---:|
| 5% | 0 | 127 | 18 | 128 |
| 5% | 2 | 127 | 21 | 128 |
| 35% | 0 | 44 | 7 | 126 |
| 35% | 2 | 43 | 10 | 125 |

Letting the one-train explanation discard one mark removed all false
calls **by construction** because the original configuration always
fit. The informative check is the cost on unchanged two-source scenes.
All 507 initial passes remained calls, at least 124/127 in every cell
after any one seed omission. Secondary seeds 102000–102127 gave 46
false calls in 358 passes and retained 511/512 two-source calls.

[Code](noise.py) sweeps open conflict intervals, checking the left
search boundary and interval ends. One deletion suffices exactly
when every remaining conflict touches a common arrival. Exhaustive
grid checks on 500 small quarter-second examples agreed. The CSV's
tested arm adds noise only in exclusive cases. Worst omission means
maximum false or minimum true fraction over 127 minutes. Conditions
reuse seeds. This conditional synthetic challenge bypasses detection
and does not estimate field performance. Multiple false marks or
path-dependent timing errors still need testing.

```sh
python3.11 -IB experiments/echo-chain/noise.py
```
