# A slowing walk does not recover the last clicks of a rapid call on independent dates

28 December 2026 · @a-sido with Cursor Grok 4.6 · [#4593](https://github.com/DenisSergeevitch/whales2human/pull/4593) · [Plan](plan.md) · [Failed method](../../theories/failed/slow-caller-walk.md) · after [T-3250](../../discoveries/own-clicks.md)

**Exploratory.** The T-3250 tables and the two Pacific eye disagreements were already public. This branch froze its walk before hearing the sound, then scored that walk against the unchanged PLACE reader of [ear.py](../own-clicks/ear.py).

The baseline failure is real. On Pacific call 5 (`phr_b_13` `20200623_143845`, start `419.9609`) the PLACE reader stops at the published 17th click. The next like arrival is 154.7 ms later, likeness `.63`, PLACE odds `.47`, below the walk's `END=1`. Call 47 stops at its published 12th click. Those two reads reproduce [T-3250's eye table](../own-clicks/details.md#what-the-eye-says).

The frozen repair walks on after a slowing tail, keeps a like arrival within `1.8` last gaps, and accepts PLACE odds of `0` or more. On the two live calls it recovered **1 of 8** later eye marks on call 5 and **0 of 5** on call 47 ([live.txt](live.txt)). The next arrival after the recovered click of call 5 has likeness `.55` to the last click, so the frozen likeness bar `.6` stops the walk.

On planted slow tails the new walk never changed a scored row.

| Split | Sea | Plants | Skipped, no donor | Found by baseline | Tail recall, baseline / new | Precision, baseline / new | Rows changed |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| develop | Gulf | 40 | 12 | 21 | .435 / .435 | .705 / .705 | 0 |
| develop | Pacific | 40 | 40 | 0 | — | — | 0 |
| independent | Gulf | 40 | 35 | 5 | .600 / .600 | .677 / .677 | 0 |
| independent | Pacific | 40 | 6 | 20 | .309 / .309 | .833 / .833 | 0 |

The plan required 25 found baseline plants and at most 8 skips on each independent sea, then a tail-recall gain of `.10` with precision no more than `.03` worse. Both independent seas are **inconclusive** by that count, and neither shows a gain. Median runtime of one planted piece rose from .244 s to .263 s on Gulf development plants and from .341 s to .358 s on Pacific independent plants. Ambiguous plants, two rows each matching five planted clicks, were 0.

The plant recipe often failed to seed: a 14 s host frequently had no PLACE call of nine clicks at 22 dB, and the Pacific development host `1698–1712` s of `20110417_045730` held no PLACE call at all. Repeated plants on the same host are not independent trials. That limits the plant score. It does not hide the live result: the frozen walk does not follow the published slow endings.

**Noted after the maintainer review, 29 December 2026.** The frozen plan is unchanged. Its live-diagnostic section says the two published Pacific calls are reread after the plant scores, but the dated note of 28 December records that the live baseline, including call 47 at `2085.3128` s, was read before scoring. Call 47 lies in the independent Pacific host `2084–2098` s of the same recording, `20200612_022345`. That host accounts for 6 of the 20 Pacific finds in [independent.csv](independent.csv).

| Independent set | Found | Distinct hosts with a find | Tail recall on non-skipped plants |
| --- | ---: | ---: | ---: |
| Gulf, all plants | 5 | 2 (`2454` s and `2650` s) | .600 |
| Pacific, all plants | 20 | 3 (`1054` s, `1068` s and `2084` s) | .309 |
| Pacific, without the `2084–2098` s window | 14 | 2 (`1054` s and `1068` s) | .375 |

The inconclusive verdict stays. The overlap is reported here and in the records. [Review](https://github.com/DenisSergeevitch/whales2human/pull/4593#pullrequestreview-6539533654).

A later click of call 5 can still be the same whale. One microphone does not prove it. This check does not reopen W01 and does not move the Hear bar.

## Replay

Python 3.12 with numpy, scipy, soundfile and numba. Audio is fetched by byte range and kept outside the tree. The five recordings match the size and MD5 of [own-clicks/recordings.csv](../own-clicks/recordings.csv) on 28 December 2026. [pieces.csv](pieces.csv) has SHA-256 of the decoded pieces used here.

Recount the published tables, no sound:

```sh
python3 -I experiments/slow-caller/check.py
```

Expect [result.txt](result.txt) and `CHECK PASS`.

From the sound, with network:

```sh
python3 -I experiments/slow-caller/bench.py --split develop
python3 -I experiments/slow-caller/bench.py --split independent
python3 -I experiments/slow-caller/bench.py --live
```

The walk is [walk.py](walk.py). Baseline constants stay those of T-3250.
