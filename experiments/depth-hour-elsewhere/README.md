# Are whales an hour apart alike in depth at Savannah Deep and Wilmington? These tables cannot tell yet

[Hunting whales share a depth for an hour or two](../../discoveries/shared-hour.md) at Blake Escarpment. That page says what would refute it: whales an hour apart at another site, too far away to be one animal, that are no more alike than whales of other days. **We ran that test for depth at two other sites. It is undecided.** Only 84 whales have a partner far enough away, on 16 station-days.

@cheack with Claude Code · 2026-12-25 · [#3108](https://github.com/DenisSergeevitch/whales2human/pull/3108) · [Plan, public before the score](plan.md) · Published table, no audio

## Planned result

Correlation of the depths of two whales of one site, recordings 0.2 to 1.5 hours apart, at least 2.4 km and 2 m/s apart. 0 is no relation. The widened interval ([T-2716](../day-intervals/README.md)) decides.

| Version | Score | Widened interval | Line to contradict | Whales, station-days |
| --- | ---: | ---: | ---: | ---: |
| Plain | +0.20 | −0.28 to +0.83 | upper end below +0.17 | 84, 16 |
| Less the usual depth at the spot | +0.14 | −0.33 to +0.76 | upper end below +0.16 | 65, 14 |

**UNDECIDED.** Before the score we found that whales as alike as at Blake Escarpment would pass here in only 23% of draws ([power](power.txt)). So this is no mark against the finding. [Output](score.txt); a second program written from the plan gives the same numbers ([recount](recount.txt)).

## Without a vote

Without the rule that the two places must be far apart, so **one whale heard again can count**:

| Time between recordings | Plain, widened | Less the spot, widened |
| --- | --- | --- |
| 0.2 to 1.5 hours (planned) | +0.32 (+0.13 to +0.53) | +0.40 (+0.19 to +0.64) |
| 1.5 to 6 hours (added after the score) | +0.09 (−0.08 to +0.30) | +0.08 (−0.10 to +0.25) |
| 3 days or more (added after the score) | −0.01 | −0.00 |

The shape is the one seen at Blake Escarpment: alike within an hour or so, much less later. It cannot say whether that is several whales or the same ones staying.

All other checks in the plan are too thin to say anything ([output](after.txt)). The plan also listed 1.5 to 6 hours and three days with the far rule. Those are empty, and could not be otherwise: a whale swims 10.8 km in 1.5 hours at 2 m/s, and no two places of one site here are more than 8 km apart.

## On the depths placed again, added after the score

[#3016](../upright/README.md) of @abarsegov, merged after our score, places the same whales with another person's shape and vertical of the recorders. On its [table](../upright/elsewhere.csv) ([program](vertical.py), [output](vertical.txt)), no vote:

| Same test | Plain, widened | Less the spot, widened | Whales, station-days |
| --- | --- | --- | --- |
| Planned partners | +0.25 (−0.15 to +0.75) | +0.36 (−0.15 to +1.01) | 75 and 67, 15 |
| Without the far rule | +0.36 (+0.17 to +0.60) | +0.48 (+0.24 to +0.76) | 511 and 466, 61 and 57 |

The scores are a little higher and the answer is the same: undecided.

## Limits

- Two small sites of one project. Depths come from echoes. The plan used the published table. [#3016](../upright/README.md) has since placed the depths again, see below; [#2967](https://github.com/DenisSergeevitch/whales2human/pull/2967) is still open.
- The far rule leaves little: recorders hear hunting whales within a few kilometres.
- **What would settle it:** a recorder array that hears farther, or much more time at these two sites. Nothing here shows that one whale listens to another.

## Repeat it

```sh
cd experiments/depth-hour-elsewhere
python3 hour.py count     # count.txt
python3 hour.py power     # power.txt
python3 hour.py score     # score.txt
python3 hour.py after     # after.txt
python3 -I recount.py     # recount.txt
python3 vertical.py       # vertical.txt, added after the score
```

Needs numpy. Under a minute in all. Input: [`elsewhere.csv` and `escarpment.csv`](../depth-elsewhere/) of [#2559](https://github.com/DenisSergeevitch/whales2human/pull/2559) by @abarsegov, checksums in [`hour.py`](hour.py).
