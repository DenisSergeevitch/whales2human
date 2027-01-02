# Watkins 4-Channel Physical Duplicate Witness (v2) and Joint 4-Channel 3D TDOA Tracker Benchmark

Pre-registered engineering and method-validation study evaluating:
1. **Witness v2 (`classify_zero_shift_v2`):** A zero-shift same-3D-bearing physical duplicate witness that masks leader `p`'s `p0` arrival (`+-2.5 ms`) on channels C and D, guarding against false duplicates when a second whale is faint (`0.25x`) or completely absent (`0.00x`) on C and D.
2. **Joint 4-channel 3D TDOA tracker (`joint4_v6`) vs baseline pairwise `separate.py` (`V0_base`):** Direct comparison on unfiltered 4-channel Watkins S63W audio and an equal-SNR 7-scenario planted 4-channel synthetic suite (`S1a_p1_louder`, `S1c_ref_echo`, `S1d_4ch_echo`, `S2_close_2w`, `S2b_1.00x`, `S2b_0.25x`, `S2b_0.00x`), plus incommensurate shifted-null checks (`+23.137 s`, `+47.319 s`), #456 leave-one-channel-out 3D bearing separation, and #2846-style 5-click ordinary-train continuity diagnostics.

## Files

- [plan.md](plan.md) -- Pre-registered protocol and pass/fail gates (frozen before scoring).
- [groups.txt](groups.txt) -- 39 four-channel groups partitioned into `development` (14 groups, 2 dates), `reused_s63w` (23 groups, 6 dates, reused benchmark from #3021), and `fresh_1972` (2 groups, 1 date, untouched prior to freeze).
- [inputs.sha256](inputs.sha256) -- Pinned SHA-256 checksums and Internet Archive `wmmsdb` URLs for all 156 FLACs.
- [fetch_inputs.py](fetch_inputs.py) -- Checksum-verified downloader (supports `--role`, `--seed`, `--check-only`).
- [joint4_bench.py](joint4_bench.py) -- Frozen benchmark script (requires Python 3.11+, `numpy`, `scipy`, `soundfile`).

## Replay Commands (from repository root)

Run the offline downloader tests with `python3 -I experiments/watkins-joint4-tracker/test_fetch_inputs.py` (standard library only).

Keep `$D` outside the checkout; never commit S63W audio files.

```sh
E=experiments/watkins-joint4-tracker
python3 -I "$E/fetch_inputs.py" "$E/inputs.sha256" "$E/groups.txt" "$D" --role evaluation
python3 -I "$E/joint4_bench.py" "$D" --repo-root . --role evaluation --workers 4 --out-txt "$D/result.txt"
```

To verify on the spent development cohort as well:

```sh
python3 -I "$E/fetch_inputs.py" "$E/inputs.sha256" "$E/groups.txt" "$D" --role development
python3 -I "$E/joint4_bench.py" "$D" --repo-root . --role development --workers 4
```
