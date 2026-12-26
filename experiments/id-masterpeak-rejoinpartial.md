# Partial assignment improved complete recovery at the cost of more false links on coarse grids

@alitsvin with Codex · [#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) · [Plan](id-masterpeak-rejoinpartial-plan.md) · [Code](id-masterpeak-rejoinpartial.py) · [Run counts](id-masterpeak-rejoinpartial.csv)

**Only 0.1 ms met the planned criterion.** Partial assignment recovered three additional replacements without increasing either kind of turnover error. All three gains came from run 1. Clean timing tied the reciprocal rule. At 0.5 and 1 ms more variants were fully correct, but more departed sources received links and more entrants were accepted.

The [turnover simulation](id-centre-rejointurn.md) keeps the roster at five. Each scene supplies five dependent replacements with one new late fragment. All three rules receive the same matrix of root mean squared errors over the full late trajectories. Mutual requires unique reciprocal minima at or below the run 0 cutoff. Partial minimizes total link cost plus half that cutoff for each unused endpoint over all 1,546 possible matchings. Forced minimizes total cost over 120 bijections. Both assignment rules would refuse the entire scene on an exact minimum tie. None occurred. No rule receives the number of exits.

## Replacement results

Runs 1–3 supplied 93 scenes, 465 replacements and 1,860 surviving early fragments per grid. A switch is a wrong link from a survivor. Exit counts links from departed sources. Entry counts assignments to the entrant. One link can count in both columns. Complete means every survivor correct and both unmatched endpoints free.

| Grid | Rule | Survivor correct / switch / refused | Exit | Entry | Complete / 465 | Complete gains / losses vs mutual |
|---|---|---:|---:|---:|---:|---:|
| Clean | Mutual | 1788 / 0 / 72 | 0 | 0 | 393 | — |
| | Partial | 1788 / 0 / 72 | 0 | 0 | 393 | 0 / 0 |
| | Forced | 1710 / 150 / 0 | 465 | 465 | 0 | 0 / 393 |
| 0.1 ms | Mutual | 1780 / 0 / 80 | 2 | 1 | 387 | — |
| | Partial | 1783 / 0 / 77 | 2 | 1 | 390 | 3 / 0 |
| | Forced | 1539 / 321 / 0 | 465 | 465 | 0 | 0 / 387 |
| 0.5 ms | Mutual | 1607 / 39 / 214 | 40 | 41 | 246 | — |
| | Partial | 1681 / 40 / 139 | 43 | 42 | 297 | 52 / 1 |
| | Forced | 1368 / 492 / 0 | 465 | 465 | 0 | 0 / 246 |
| 1 ms | Mutual | 1435 / 135 / 290 | 97 | 95 | 166 | — |
| | Partial | 1553 / 195 / 112 | 134 | 129 | 225 | 77 / 18 |
| | Forced | 1264 / 596 / 0 | 465 | 465 | 0 | 0 / 166 |

At 1 ms partial assignment made both turnover errors in 85 variants. It directly linked the departure to the entrant in 56 of those. Forcing a bijection guarantees both errors whenever the roster changes and all five links issue.

## Intact control

Each cell gives correct / switched / refused out of 465, followed by complete scenes out of 93.

| Grid | Mutual | Partial | Forced |
|---|---:|---:|---:|
| Clean | 447 / 0 / 18 · 75 | 447 / 0 / 18 · 75 | 465 / 0 / 0 · 93 |
| 0.1 ms | 445 / 0 / 20 · 74 | 446 / 0 / 19 · 75 | 465 / 0 / 0 · 93 |
| 0.5 ms | 406 / 5 / 54 · 45 | 429 / 6 / 30 · 64 | 461 / 4 / 0 · 91 |
| 1 ms | 366 / 26 / 73 · 33 | 410 / 38 / 17 · 62 | 421 / 44 / 0 · 73 |

These are synthetic direct times from the [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) geometry by @mussolene. The fragments are known and the entrant shares the scene generator. Repeated variants cannot establish field performance or source identity. Independent tracks with observed exits and arrivals would test the tradeoff.

Codex implemented exhaustive matching, verified tie refusal on equal costs and checked the pooled mutual results against the shared replay. Run with Python and NumPy. The optional argument names the directory holding the pinned [turnover](id-centre-rejointurn.py) and [timing](id-centre-rejoin.py) modules. The default is the script directory.

```sh
python3 experiments/id-masterpeak-rejoinpartial.py
```
