# Waveform review with ungrouped late peaks

[Plan](id-weakraw-plan.md) · [all calls](id-weakraw-calls.csv) · [counts and day omissions](id-weakraw-counts.txt)

On 408 reused [#1631 queries](id-lagtag.md), replacing only the late B
events with the strongest eight channel 2 peaks per file second retained
**113/116** correct assignments after margin review. Timing gap kept
94/116. All mono peaks yielded fewer initial choices because only a
unique matching lag can issue a call.

| B stream | Initial hits / calls | Initial refusals represented / outside | Review slots | Residual hits | Gap hits | Winner hits | Margin hits |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pooled tracks |216/244|66 / 98|120|104|108|120|119|
| Top eight |184/234|86 / 88|116|97|94|112|113|
| All peaks |90/149|194 / 65|73|50|45|68|67|

The two waveform rankings beat both timing rules and their own ±500 ms
controls in hits and outsider rejections overall and after every day
omission, at both own and common quotas. On top eight, shifted winners
kept 98 and 93 hits, shifted margins 100 and 89. On all peaks these
were 52 and 46, 49 and 44. Against the 122 outside cases, winner and
margin accepted 3 and 2 for top eight, 5 and 6 for all peaks. Each
top-eight waveform review also made one represented error. Both passed
90% precision, 30% represented recall and 5% outside acceptance.
All-peaks recall failed at 68 and 67 hits of 286.

On Oct 30, Oct 31 and Nov 5, 2019, respectively, top-eight winner kept
17/21, 42/42, 53/53 and margin kept 18/21, 42/42, 53/53. All-peaks
winner kept 13/18, 24/24, 31/31 and margin kept 13/18, 24/24, 30/31.
Most remaining errors thus came from one date.

At the same 73 slots across files, winner and margin hits were 73 and
72 pooled, 70 and 71 top eight, 68 and 67 all peaks. Among the 64
queries issued in all streams, both waveform rules gave 31/31 for
every stream. Both timing rules gave 29/31. This intersection selects
unusually easy cases. No rule consistently favored subtracting rival
scores. Ceiling ties in the [other dates](id-weakmask.md) concern
pooled marks only. The included JSON has no peak substitutes there.

## Replay and limits

Use the [original inputs and environment](id-weakrecover.md), including
UNH and JASCO [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
recordings. With all three scripts and the original CSV in experiments run

```sh
python3 -IB experiments/id_weakraw.py ../inputs > experiments/id-weakraw-counts.txt
```

The script also writes the decision CSV. Residual is negative distance
in seconds. Low and high shift B by −500 and +500 ms. Shared quotas
count unshared initial offers among dropped calls. The three streams
share queries, early links and waves. This still requires offline A
tracks, early B tracks and a file-level batch. Correctness refers to
agreement with local tracks, with no inference about named individuals.
