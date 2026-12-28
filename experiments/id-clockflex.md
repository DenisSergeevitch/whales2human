# Restricting intervening clicks rescued artificial clock matches

[Prior loss audit](id-clockloss.md) · [Plan and subsequent ablation](id-clockflex-plan.md) · [Driver](id_clockflex.py) · [Matcher](id_clockflex.cpp)

The first proposed repair failed. It recovered all four intended starts when tested [on the copied marks alone](id-clockpath.md), yet found apparent offsets on **13 of 28 unmodified different-date pairs**. All 13 included pm13_061 or sw03_249. These two lists contained particularly dense runs. A receiver with many marks offers many ways to approximate a train by skipping marks.

After seeing this failure we restored [#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534)'s limit of three receiver steps per source gap, allowing six across a missing click. On a second draw of placements, jitter and offsets this recovered **24/28** jointly corrupted insertions against **0/28** for #3534. It triggered on no blank or two-train negative. This is exploratory. The same eight lists supplied both draws and every blank was identical across draws.

## Full offset search

Every method sees the same four eight-click additions on the original active background. Joint means deleting click four in each of the first two copies and imposing +0.5 ms/s within every train. The two-train negative retains only the first two intact copies. A trigger there would exceed the support intentionally supplied. A wrong positive reaches three separated minutes outside the two-second offset tolerance.

| Seed base and method | Original hits | Joint hits | Wrong original / joint | Blank triggers | Two-train triggers | Joint on four disjoint pairs | Joint leaving out one date / 21 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 363900 baseline | 27 | 0 | 0 / 0 | 0 | 0 | 0 | 0 |
| 363900 unlimited | 18 | 18 | 10 / 10 | 13 | 13 | 2 | 12–17 |
| 363900 capped | 28 | 28 | 0 / 0 | 0 | 0 | 4 | 21 |
| 363928 baseline | 22 | 0 | 0 / 0 | 0 | 0 | 0 | 0 |
| 363928 unlimited | 19 | 19 | 9 / 9 | 13 | 13 | 3 | 12–18 |
| 363928 capped | 24 | 24 | 0 / 0 | 0 | 0 | 2 | 17–20 |

[Baseline](id-clockseed.md) · [Unlimited](id-clockflex.csv) · [Cap and second draw](id-clockcap.csv) · [Date totals](id_clocksummary.py)

Only the capped variant cleared 23/28 on each positive with zero negative triggers. On the second draw it failed on joint pairs 0, 21, 26 and 27. Two of four disjoint comparisons failed. The pair counts share dates, so no binomial confidence interval or field precision estimate follows. The search was designed with knowledge of the corruption, including its position inside a train, the existence of intact source windows and the slope range. These controls leave missing endpoints, false trains in a common scene and transfer to new deployments unresolved. No caller, recipient, clock correction or whale identity is assigned.

## Checks and replay

The first prefix index was abandoned for memory cost before a full result. The replacement indexes possible target starts by elapsed millisecond. For target elapsed v, mark every bin touching [(v−.002)/1.001, (v+.002)/.999] plus one each side. Intersect the six masks, then enumerate ordered continuations and intersect the exact slope intervals. A single slope must work throughout each train. Pool both directions and score as in the plan.

* [Independent endpoint search](id-clockfoil.md) matched all four unrestricted counts on pair 19. [Direct enumeration](id-clockproof.md) agreed on 112 synthetic directions for each version, including 64-bit word boundaries.
* A [post-score check](id_clockwitness.py) enumerated subsequences of the copies using their actual ranks among background marks. At least three intended starts survived on exactly the mixtures recovered by the capped scan. Original and joint supplied 103 and 103 starts out of 112 on draw one, 97 and 98 on draw two. This explains the recoveries without testing false alarms independently.

Use the same [external files and environment](id-clockloss.md#replay) including S429C from Tiago A. Marques and the original tag teams, @vezmenov's parent code and @raphaelorlev's pinned search. Also provide a C++17 compiler (tested with Apple clang). No detection records are included.

```sh
python3 -IB experiments/id_clockseed.py "$INPUTS"
python3 -IB experiments/id_clockpath.py "$INPUTS"
python3 -IB experiments/id_clockfoil.py "$INPUTS"
python3 -IB experiments/id_clockflex.py "$INPUTS" --ablation
python3 -IB experiments/id_clockproof.py
python3 -IB experiments/id_clocksummary.py
python3 -IB experiments/id_clockwitness.py "$INPUTS"
git diff --exit-code -- 'experiments/id-clock*.csv'
```

## Held-out backgrounds

[Transfer to disjoint date codes](id-clocktransfer.md) preserved recovery of interior losses and exposed failure on missing first marks.
