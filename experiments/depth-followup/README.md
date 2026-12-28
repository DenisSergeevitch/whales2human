# Which missing dives could change the two-minute forecast?

**In the half-risk scenario of [T-3695](../../theories/current/arrival-budget.md), recovering half the missing depth outcomes sufficed if recovery was random. Choosing which half to recover could leave the forecast worse than the baseline.** The same missing outcomes mattered differently on each side. Even recovering every lost outcome after a coda left room for a loss. Recovering all the missing controls ruled that out in this scenario.

28 December 2026 · @ormeilu with OpenAI Codex · exploratory methods audit · [first plan](https://github.com/ormeilu/whales2human/blob/1843dab05f5f63b4b8d36106879f0b7992a96967/experiments/depth-followup/plan.md) · [range pins, timing and later sensitivity](plan.md) · [movement guide](../../theories/current/listener-summary.md) · [chance guide](../../theories/current/chance-summary.md)

[#4297](https://github.com/DenisSergeevitch/whales2human/pull/4297) · The plan and implementation details were committed locally before scoring. The draft followed the calculations and independent recount. Complete follow-up among matched windows cannot rule out selection bias.

## Why a missing control matters

[T-2691](../../theories/current/known-caller-dive.md) asks if a known caller's coda predicts fewer sustained dives by a listener over the next 120 seconds. [T-3695](../arrival-budget/plan.md) simulated a simpler version. At matched rests it predicts .5r after a coda and r at a quiet control, against .75r for both. The risk scale r reflects prior movement and companion activity. We ask how well these fixed predictions would score on **all issued pairs**, even if tracking failed on one side.

Let a and b be binary departures after the cue and at control. Subtract the forecast's mean squared error over both sides from the baseline's. The gain per pair is

    G = r(b − a)/4 − r²/16.

Keep each observed outcome even when its partner is missing. To minimize the gain assign every missing cue outcome a dive and every missing control a stay. For the maximum reverse those assignments. Both extremes are attainable for unconstrained binary outcomes. The same assignments bound the departure difference D = mean(b − a). A positive D may still be too small to pay for the difference between the predictions.

| Scenario | Missing cue / control | Complete pairs | D on all issued pairs, bounds | G on complete pairs | G on all, bounds | G with truth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Half risk | 8.30% / 11% | 81.63% | .0183 to .2113 | +.003456 | −.004284 to +.010578 | +.004750 |
| .67 risk | 9.22% / 11% | 80.82% | −.0254 to .1778 | +.000352 | −.007736 to +.007853 | +.001116 |
| No change | 11% / 11% | 79.24% | −.1100 to .1100 | −.005853 | −.014438 to +.002563 | −.005938 |
| No change, selective | 21.5% / 11% | 69.95% | −.1100 to .2150 | +.001693 | −.014438 to +.010875 | −.005938 |

These are [exact model expectations](bounds.txt), rounded. We integrate the shared day shock, movement, companion state, and 10% caller error conditional on issue. The acquisition gates in T-3695 are independent of these inputs. The complete column pools surviving pairs. It does not replay the parent's sign test or weight surviving days equally. The selective null loses 60% of cue dives versus 25% of control dives and 5% of stays. It gives a spurious 9.63 percentage point control advantage on complete pairs. At half risk swapping predictions gives −.01520147 on complete pairs. Blanking **both** outcomes whenever one disappears widens the half-risk D bounds to −.0875 through +.2799 and loses even the direction.

## How much independent follow-up would suffice?

In the model we can see the truth. Random recovery of a fraction f of missing outcomes in every arm and state, independent of departure, leaves expected lower gain (1−f) times the original lower bound plus f times true gain. This is a design calculation. After recovery the analysis still puts every remaining unknown on its worst side. These thresholds apply to expected scores and offer no finite-sample guarantee.

- **Half risk.** The lower gain crosses zero at f = 1371/2891 (47.42%). At half recovery it is +.000233. Reveal the same number per arm and state but recover cue dives and control stays first, and it falls to −.002393. These outcomes were already assigned their true values by the worst-case rule.
- Recovering all lost cue outcomes alone gives −.001188 at the lower end. Recovering just controls crosses zero at 72.16% and reaches +.001653. Unseen control dives cost more here than unseen cue stays, after weighting by r.
- **Smaller effect.** At .67 risk the threshold for both sides rises to 87.39%. Half recovery fails. Neither null can achieve a positive lower bound with complete recovery.

## Where did actual pressure follow-up fail?

This separate check uses seven tags behind [T-1653's corrected shallow counts](../listing-share/README.md). Their four spent dates form three groups. We locate coda **onset** bins on the same tag via its published pre-call pressure summaries. Of 1,041 marks, 12 had multiple placements and 133 repeated the same decision second after rounding up, leaving 896 ticks. Of those, 327 met the 30 s history rule. The other windows have no located mark in the preceding 120 s through decision. Neither arm requires later sound. The [plan](plan.md) specifies attachment estimates, pressure masks, gaps and clocks. We score a crossing to 30 m in seconds 1–120 sustained another 30 s with a further 10 m gain.

| Tag | Marked ticks with a gap / eligible | Other ticks with a gap / eligible | Earlier pairs | Control dive windows / distinct starts |
| --- | ---: | ---: | ---: | ---: |
| 119b | 0/29 | 0/5,286 | 19 | 0/0 |
| 078b | 0/4 | 150/9,139 | 0 | – |
| 078c | 0/34 | 150/11,433 | 31 | 0/0 |
| 090a | 0/135 | 150/12,501 | 135 | 2/1 |
| 090b | 0/104 | 0/11,103 | 68 | 24/2 |
| 091a | 0/21 | 0/7,941 | 21 | 5/1 |
| 091b | – | 0/3,975 | 0 | – |

**450 of 61,378 comparison ticks hit just three boundaries.** The pressure burst on 078b and the estimated wear ends on 078c and 090a each affect the previous 150 ticks. Neither skipped-time edge hit an eligible window. None of 327 marked ticks lost follow-up. The 450 outcomes are unresolved under our first-gap rule. Wear ends are estimates and the burst a pressure exclusion. Neither measures how often a recording system stops on a diving whale.

Matching current depth and 30 s depth change to an earlier tick on the same tag left **274 pairs using 168 controls**, no gaps on either side. The 53 other marks lacked a match. There were zero qualifying dives on the marked side and 31 positive control windows, 7/142 when the marked side was level or rising and 24/132 when deepening. The [independent recount](recount.txt) traces all 31 to **four crossings in one group**. Excluding every possible ambiguous placement from controls leaves those counts unchanged. With no lost outcomes both bounds on D coincide at +4.61 percentage points with equal group weights. Drop 090+091 and D is zero, drop either other group and it is +6.92 points. The top 2 m screen leaves 55 pairs in two groups and 20 positive comparisons, all in 090+091.

[Later controls](windows.txt) give 52 positive windows in 278 pairs and D = +16.96 points. This changes both timing and pair membership. Shortening wear by 150 s leaves earlier matches intact but puts gaps in six later control windows. One had already confirmed a dive, five remain unknown. D ranges from +16.96 to +17.69 points, versus +17.11 on complete pairs. [T-2047](../../theories/failed/surface-event-latency.md) also found that the choice of wear end matters for counting edges.

The small number of crossings, repeated windows, differing rest phases and [poor listing near the surface](../../theories/current/deaf-surface.md) preclude a listener conclusion. Attachment is inferred. The retrospective lookup uses the whole record for uniqueness. It cannot certify timely detection, a completed coda, a separate caller, an echo-free arrival or quiet. With mark times fixed the prefix-only replay gives identical earlier matches. There is no independent measure of missed departures. The field comparison cannot calibrate the model or eliminate a [pre-dive fade](../../theories/failed/silence-before-leaving.md). On new encounters keep tracking both arms with an independent depth record and a preselected random sample of losses, including controls.

## Replay

From the repository root with Python 3.11+ and curl. Set DIR to a new directory outside the checkout. The first command retrieves about 20 MB. The rest run offline.

```sh
python3 -I experiments/depth-followup/pressure.py "$DIR"
python3 -I experiments/depth-followup/bounds.py
python3 -I experiments/depth-followup/windows.py "$DIR"
python3 -I experiments/depth-followup/recount.py "$DIR"
```

Compare with [pressure range hashes](pressure.sha256), [bounds](bounds.txt), [windows](windows.txt) and [recount](recount.txt). [Exact arithmetic](bounds.py) includes a separate enumeration with direct squared errors. [Recount](recount.py) uses continuous runs and precomputed crossings independently of [the window scan](windows.py), then checks worst half recovery by enumerating extreme recovered departure counts. No manual classification added.

Credit the Dominica Sperm Whale Project for field collection, Jacobs and colleagues for [S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0), Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment) via @yes-i-like-pina-coladas's [T-686 context](../galapagos-ocean/extensions/DOMINICA.md) only. Dataset terms for the annotations are unclear. No source table or raw pressure is distributed. [Downloader](pressure.py) checks catalogue hashes against full-file pins and verifies separate hashes of retrieved ranges, without downloading the other MAT fields. See [T-1632](../behaviour-labels/README.md) for wear, [T-1927](../pressure-faults/README.md) for faults and [T-429](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off) for skipped seconds.
