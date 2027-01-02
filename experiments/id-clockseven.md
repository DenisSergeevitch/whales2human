# A seven-click extension for missing first and last marks

[Plan](id-clockseven-plan.md) · [Matcher](id_clockflex.cpp) · [Driver](id_clockseven.py) · [Scans](id-clockseven.csv) · [Contrasts](id_clocksevensummary.py)

The [capped search](id-clocktransfer.md) needs both endpoints of an eight-click source window. We added an eligible seven-click window that can begin one mark later or end one mark earlier. The extra path must match every source mark with at most three receiver steps per gap. We retained the elapsed-time tolerance, slope interval and bidirectional search. Both versions now abstain if qualifying band starts span more than two seconds.

We reused the 38 date pairs from the overlap exclusion and changed the insertions. These are familiar backgrounds. Each positive has four trains with a delay slope of +0.5 ms/s. First, last and interior remove one specified click from each of the first two copies. Random removes one click from each of all four. An unchanged pair and two intact copied trains should not trigger. A rival mixture contains two different artificial alignments with four intact trains each. Naming either as the unique clock fails the test.

## Recovery improved, but the uniqueness rule failed

**The union recovered 34/38 first-click and 35/38 last-click challenges. It also chose a single clock on two of 37 mixtures with competing alignments.** Both failures matter for source attribution. An apparent winner does not establish a unique correspondence.

| Positive challenge | Previous capped rule | Seven alone | Union | Union after leaving out one pair / 37 |
|---|---:|---:|---:|---:|
| First missing | 3 | 32 | 34 | 33–34 |
| Last missing | 3 | 33 | 35 | 34–35 |
| Fourth missing | 37 | 0 | 37 | 36–37 |
| Random omission in all four trains | 23 | 0 | 33 | 32–33 |

Each row counts 38 attempts. Pair 4 again had no feasible placement and counts as a miss. All three primary positives cleared the required 32 hits. No accepted positive was at a wrong lag. No method triggered on 38 blanks or 37 two-train negatives. All 37 rival mixtures triggered before the veto. The previous rule withheld 34 decisions, seven alone withheld 29 and the union withheld 35. The planned requirement was 37.

[Post-score exhaustive rescans](id_clocksevenfail.py) reproduced the two union failures. On pairs 11 and 31, the first offset had three and four separated minutes respectively. The second had only two minutes within ±2 seconds in each case. The veto never saw a qualifying competitor. This tests abstention under artificial ambiguity. Neither accepted offset was invented.

[Counting only intended paths](id-clocksevenpath.md) gives 33, 34, 36 and 33 supported mixtures respectively. Pair 20 accounts for the extra union hit on each of the first three arms. Full rescans agreed. Stripping the receiving background gave four forward minutes near the intended lag on each arm but also removed the step-limit pressure. These checks cannot identify the emitter or validate a natural alignment.

## Verification and replay

The driver scans each blank exhaustively. An insertion can affect an origin only if the new mark occurs within the next 21 receiver index steps or at the origin itself. The longest allowed path uses five steps of up to three indices and one of up to six. Source windows need at most seven. We therefore preserve unaffected matches by timestamp, rescan affected origins with context, and compare the resulting origin sets against exhaustive scans on the three shortest pairs (1, 4 and 29) for every available arm.

* [Independent search](id-clocksevencheck.md) checks all seven arms of pair 1 using a different index. [Voting tests](id-clocksevenvote.md) independently enumerate minute subsets on 2,063 synthetic cases.
* The [known reference](id-clocksevenref.md) retains the same lag and three separated minutes. Both searches have 25 origins in the winning band and 73 distinct matched pairs across possible paths. Twenty-two origins have multiple paths. This one date provides no estimate of identification accuracy.

Use the [previous external inputs](id-clockloss.md#replay) and a C++17 compiler. Credit Tiago A. Marques and the original tag teams including DSWP for S429C, @vezmenov for T-1627 and @raphaelorlev for the #3534 insertion design and scoring rule. No raw records are included.

```sh
python3 -IB experiments/id_clockseven.py "$INPUTS"
python3 -IB experiments/id_clocksevencheck.py "$INPUTS"
python3 -IB experiments/id_clocksevenpath.py "$INPUTS"
python3 -IB experiments/id_clocksevenref.py "$INPUTS"
python3 -IB experiments/id_clocksevenvote.py
python3 -IB experiments/id_clocksevensummary.py
python3 -IB experiments/id_clocksevenfail.py "$INPUTS"
git diff --exit-code -- 'experiments/id-clockseven*.csv'
```
