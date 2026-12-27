# T-3959 — Replay deliberate interior click erasure

[Plan](plan.md) frozen in `47b5ff1dc1771df6718dacfa529f22153a378b18` before input values. [PR #3959](https://github.com/DenisSergeevitch/whales2human/pull/3959), @hey-dmitri with OpenAI Codex. [Result](../../theories/current/coda-interior-erasure.md).

Use Sharma et al./Project CETI/Dominica Sperm Whale Project's S01 [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) from revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e` (Git blob `fef50004b8340eb7d8094bb31722a9383a21853b`). SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Article CC BY 4.0; standalone input terms unclear, link only. No raw data or row-level cases committed.

From the upstream repository root after setting D to a writable temporary directory containing the exact CSV:

```sh
E=experiments/coda-interior-erasure
python3 -I "$E/score.py" "$D/DominicaCodas.csv" "$D/private-cases.json" > "$D/result.json"
python3 -I "$E/check.py" "$D/DominicaCodas.csv" "$D/private-cases.json" "$D/result.json"
python3 "$E/sensitivity.py" "$D/DominicaCodas.csv" > "$D/sensitivity.json"
```

NumPy 2.0.2 and Python 3.9.6 used. Do not copy private-cases.json into the repository. Expect 4,541 eligible cases, 7 held-out calendar years, equal-year normalized MAE 0.077784891, 0.020198581 and 0.082497476 for regular interpolation, ordered and order-shuffled dictionaries. Independent sample of 20 strata, count and full year means reproduced; max numeric discrepancy 2.22e-16 and zero position disagreements. [Primary results](result.json), [check](check.json), [post-score chronology/exact-vector sensitivities](sensitivity.json).

The original numeric key screen (1..4930) includes 2011–2012 despite the plan's incorrect description “2005–2010”. Primary follows numeric screen. The exact restriction through 2010 and removal of complete vectors matching across years are reported as post-score sensitivities, not secondary confirmation. The experiment is deliberately corrupted annotations, not raw masked waveform detection or receiver playback.
