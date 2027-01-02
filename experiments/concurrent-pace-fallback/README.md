# T-3557 · Falling back to pace when two tag votes conflict

@SeiOkami with Codex · 29 December 2026 · [#4649](https://github.com/DenisSergeevitch/whales2human/pull/4649) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/56d6b1e7ecbc9b133463733ee406690dc813cffb/experiments/concurrent-pace-fallback/plan.md) · [Parent experiment](../clicks-without-direction/README.md#two-trains-at-once)

On four reused dates, the rule recovered **440/594 list assignments** compared with **398/594** for pace and **429/594** for joint acceleration. Its gains averaged 7.02 and 2.29 percentage points respectively with equal date weights. It lost to joint acceleration on 31 March 2015, so it failed the frozen requirement to improve on both rules on every reference date. Requiring the two votes to retain their assignment under either train-origin convention on the full tested clock grid accepted 0/594, returning the pace score.

## Where the fallback helped

Take two overlapping 48-mark trains already separated in the original analysis. If each tag's full acceleration score prefers a different train, take both choices. If the votes conflict or tie, use the original pace rule. The comparison gives all three policies the same pair of annotated trains and stays retrospective. List assignments are used as the answer key. The tags can hear emissions from an untagged animal, and neither the separate nor the joint decision identifies the physical source.

| UTC date | Fallback policy | Pace alone | Joint acceleration | Independent votes divided | Correct among divisions | Pace correct among divisions | Pace correct on fallback |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 95/131 | 91/131 | 85/131 | 83 | 60 | 56 | 35/48 |
| 2015-03-02 | 133/159 | 126/159 | 119/159 | 83 | 68 | 61 | 65/76 |
| 2015-03-31 | 97/171 | 81/171 | 112/171 | 84 | 56 | 40 | 41/87 |
| 2015-04-01 | 115/133 | 100/133 | 113/133 | 94 | 86 | 71 | 29/39 |
| 2014-04-16, additional | 30/52 | 25/52 | 34/52 | 29 | 18 | 13 | 12/23 |
| 2014-04-24, additional | 101/121 | 92/121 | 97/121 | 67 | 61 | 52 | 40/54 |

The complementary votes gained 42 assignments over pace on the reference dates. The policy then gave up 15 assignments to joint acceleration on the 31 March conflicts alone. On those 87 conflicts, joint acceleration gave 56 correct and fallback pace gave 41. The nominal policy missed 36, 26, 74 and 18 assignments across the four primary dates. The summary gives the first same-train conflict at ordinal positions 1, 3, 1 and 1 within each scored date. Individual mistake timestamps and the joint correctness of two alternative decisions on each conflict are unavailable.

Leaving out one reference date gave +5.60 to +8.35 points over pace and +0.12 to +5.98 over joint acceleration. Giving the linked 119, 090 and 091 dates one group vote and 061 the other gave +6.15 and +4.46 points. These are design sensitivities on the same deployments. On the two scored additional dates the policy got 131/173, versus 117/173 for pace and 131/173 for joint acceleration. With equal date weights it lost to joint acceleration by 2.19 points there. On 10 April 2015 none of the 24 available pairs met calibration. No clock-stable acceleration choice survived on the additional dates (0/173), where pace scored 117/173.

## Replay

From the repository root, Python 3.11+ and a checkout with the pinned Git object. Both commands verify the normalized transcript SHA-256 listed in the plan. In a sparse worktree the programs read the pinned Git object when the transcript is absent. The scorer replaces pace credit only in the accepted set. The checker independently parses the public rows and adds the complementary and fallback credits in doubled integers. It verifies all date cells, panel averages, omissions and the decision. The parser fix in [4714dba4175b59fc9ca853aa48ca4d36d1a1575a](https://github.com/SeiOkami/whales2human/commit/4714dba4175b59fc9ca853aa48ca4d36d1a1575a) accounted for repeated labels in the clock rows after the first run ended with a parse error, before a complete score. No planned rule or threshold was revised.

```sh
python -I experiments/concurrent-pace-fallback/score.py
python -I experiments/concurrent-pace-fallback/check.py
```

Expect `reference nominal 440/594`, `Nominal policy gate: FAIL` and `Independent recount agrees on six dates, two panels, all contrasts and the gate.` Credit @EugenDeSavoyen for the published [T-3557 transcript](../clicks-without-direction/overlap.txt), Marques et al. and the Dominica Sperm Whale Project for the S429C annotations, Jacobs et al. for S06 v2 (CC BY 4.0), and @yesetsissenov for S1821W. Only the published aggregate evidence is used. The next test needs new occupied tags synchronized with an independent sound localization reference, including overlapping trains and cases where neither wearer emitted.
