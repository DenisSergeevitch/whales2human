# The historical waveform cutoff lost 22 hits and still passed a masked seed

[Plan](id-weakfuture-plan.md) · [calls](id-weakfuture-calls.csv) · [cutoffs and file counts](id-weakfuture-counts.txt)

The [interior review](id-weakmask.md) retained 38 correct calls at the
within-file winner quota. Using only older original dates reduced this
to **16 correct and zero natural errors**. All 16 came from Nov 1,
2019 (29 at quota). Nov 4 and Nov 11 dropped from two and seven to
zero. Nov 6 had no eligible windows. All remaining hits were also
accepted at quota. Only 16/99 represented queries were recovered.

The pooled timing gate initially refused 23/99 represented, 23/25
outside and 93/99 masked trials. Each column below counts answers.
The two error columns refer to separate challenges.

| Earlier median | Correct represented | Wrong represented | Outside | Hidden seed |
|---|---:|---:|---:|---:|
| Waveform winner |16|0|0|1|
| Negative absolute residual |26|0|2|2|
| Timing gap |36|0|1|undefined|
| Winner −500 ms |19|0|0|2|
| Winner +500 ms |25|0|1|0|

Only 134 Oct 30–31 calls entered Nov 1 and 4 calibration. Adding Nov 5
gave 244 for Nov 11. Both medians happened to equal 0.735243, independently
checked against the saved original winner CSV. Removing the correct
seed retained a false 0.874735 call on Nov 1, AMAR384 210618Z, sample
552032, track 3 assigned to 2. The current file quota retained the
same error. Timing gap is omitted for masked review because a single
remaining candidate lacks a rival.

Neither perfect rejection nor greater coverage survived. The different
volumes and six masked timing calls, all on Nov 1, preclude a reliability
claim. Only score calibration was chronological. The extension reuses
offline directional tracks and automatic labels, with no verified identity.

Use the same [ADEON data and environment](id-weakmask.md), including
both audio folders. Low and high mean −500 and +500 ms. Residual and
gap are in 16 kHz samples. The script checks quota agreement on the
full natural extension and regenerates the CSV.

```sh
python3 -IB experiments/id_weakfuture.py ../inputs > experiments/id-weakfuture-counts.txt
```
