# Two listeners on *a* and *i* codas

T-3608 · [Result](../../theories/current/coda-two-listeners.md) · [Plan](plan.md) · [#3608](https://github.com/DenisSergeevitch/whales2human/pull/3608)

| File | What it is |
| --- | --- |
| [score.py](score.py) → [score.txt](score.txt) | Every number of the page, a few seconds. What was added after the score is printed under its own heading |
| [check.py](check.py) → [check.txt](check.txt) | A recount by a separate agent that had the plan, before its notes, and the sources, but not our program or numbers. All counts agree, shares correct within 1 point. It pools the variation between clicks in another way |
| [pairs.csv](pairs.csv) | The matched pairs: tag, whale, coda numbers, seconds and metres apart, share correct of both listeners |
| [letters.csv](letters.csv) | Letter of each click of the 91 Atwood clips, and whether it is overloaded |
| [clips.csv](clips.csv) | Clip number of S07 and coda number (`codaNUM2018`) |

Put the three public tables in one folder as `clickspec.csv` ([S293P](../../SOURCES.md#s293p-paired-click-spectra), SHA-256 `f9a0c558…`), `codamd.csv` ([S58B](../../SOURCES.md#s58b-spectral-labels), `e3fc6b40…`) and `retag.csv` ([S19A](../../SOURCES.md#s19a-retagged-deployment), `17b37605…`), and the clips `1206.wav` to `1422.wav` of [S07](../../SOURCES.md#s07-wham-clips) in another. Then, with numpy, pandas and soundfile:

```sh
python3 experiments/coda-two-listeners/score.py TABLES CLIPS > score.txt
```

Expect `64 pairs` with `broad 0.625  detail 0.898`, `31 pairs` with `broad 0.638  detail 0.879`, and `keep 176 of 248 clicks`. `check.py` wants everything in one folder: the three tables, `retag_context.csv`, `clips.csv`, `letters.py`, `letters.json` and the clips in `clips/`. No manual step. Depth comes from the committed [retag_context.csv](../galapagos-ocean/extensions/dominica/retag_context.csv).

**How clips and codas were linked.** Clip N of 1204 to 1422 is coda N + 3727. We kept a clip if its length is the coda plus one second within a millisecond, the coda has a manual label, and its 3 to 10 clicks are at least 25 ms apart. No sound, spectra, labels or depths of others are in this folder.
