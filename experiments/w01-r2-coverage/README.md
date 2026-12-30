# W01 · A full second of follow-up for both sides of the comparison

**Reader 2 counted three clicks after a slowdown and zero after an ordinary click when both were followed by the same three arrivals.** The arrivals were at 650, 700 and 750 ms after each anchor. Counting the planted clicks in a full second gives three on both sides. The reader's trigger-dependent search made the slowdown look worse by one hit in this pair, where the fixed-window comparison ties.

2026-12-29 · @SeiOkami with OpenAI Codex · [#4635](https://github.com/DenisSergeevitch/whales2human/pull/4635) · [Plan](plan.md) frozen in `78e8b4da0a227d74febc02d0d41faef19535e812` · [Replay](check.py)

## When the reader stops looking

[W01](../../discoveries/closing.md) predicts at most two more clicks after a rapid opening and a slowdown. [T-4515](../../theories/current/s08-causal-6ch-w01.md) follows a bearing and measures the outcome in one second. Its updated Reader 2 searches the whole second after a slowdown trigger. Before it issues, it only searches up to 600 ms from the last accepted click. The peer scorer has no independent per-click Reader 2 counts and counts the clicks in that stored, potentially shorter sequence. An audio coverage flag can establish that recording samples exist through the window. It cannot establish that the reader searched them from the peer anchor.

The two planted trains have the same 40 ms opening pace and preceding gap. Click 9 closes a 110 ms gap in one and a 40 ms gap in the other. The 70 ms difference in elapsed time satisfies the published matching rule. Both follow-ups have identical clicks on three aligned channels. The archived scorer matches the pair with or without the preceding-gap screen.

| Same continuation after each click 9 | Reader 2 counts, forecast / peer | Fixed one-second counts, forecast / peer | Forecast minus peer hits, Reader 2 / fixed |
| --- | --- | --- | --- |
| 650, 700, 750 ms | 3 / 0 | 3 / 3 | −1 / 0 |
| 350, 400, 450 ms | 3 / 3 | 3 / 3 | 0 / 0 |
| No more clicks | 0 / 0 | 0 / 0 | 0 / 0 |

The replay uses the archived Reader 2 and matched-peer functions. An integer-millisecond count and a separate binary search on planted sample indices agree on the fixed-window counts. The observed difference is a deterministic counterexample for fully covered, noiseless audio with known sources. The rate and direction of any bias on field recordings remain unmeasured.

## What the published Hawaiian tables can tell us

We replayed the already scored S08 summaries in [T-4515](https://github.com/DenisSergeevitch/whales2human/pull/4515). Both published matching rules and an independent decimal enumeration returned zero peers. All five Reader 2 forecasts had one-second audio coverage and two were hits. Three misses had 12, 15 and 21 later clicks respectively in the stored Reader 2 outcomes. No additional rapid opening appeared in B.

| Original stratum and field encounter | Date | Reader 2 hits / covered forecasts |
| --- | --- | --- |
| A · 1706-77 | 2017-07-22 | 1 / 1 |
| A · 1706-176 | 2017-08-21 | 0 / 1 |
| A · 1705-392 | 2017-11-26 | 0 / 1 |
| A · 1705-420 | 2017-12-01 | 1 / 2 |
| All A without 2017-12-01 | | 1 / 3 |
| All B | | 0 / 0 |

The 2/5 is the archived raw outcome. With no matched cases there is no Hawaiian peer comparison to correct, and T-4515 remains underpowered. These summaries contain no independent follow-up extracted for an ordinary Reader 2 click. The next acoustic test should start an identical full one-second same-source search from every eligible forecast and peer anchor, applying the same waveform acceptance criteria and checking sensitivity to quiet or competing arrivals. This concerns the caller's sequence at the recorder. It does not test a listener or close the W01 boundary question.

## Run the audit

```sh
python -I experiments/w01-r2-coverage/check.py
```

Requires Git history containing the [pinned revision and checksums](plan.md#frozen-inputs-and-prior-uses) and Python with NumPy. The command includes a digest check, matched witness, controls, original table inventory and independent counts. It prints `Reader 2 observation-window audit verified` on success. No field audio is read. The pinned files credit @kirill-developer's T-4515 and the NOAA Pacific Islands Fisheries Science Center [HICEAS towed-array data](https://doi.org/10.25921/e12p-gj65) used for [S08](../../SOURCES.md#s08-hawaiian-array).
