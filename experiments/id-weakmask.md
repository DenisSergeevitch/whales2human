# The timing baseline reaches the ceiling on other dates

[Plan](id-weakmask-plan.md) · [calls and refusals](id-weakmask-calls.csv) · [daily results and omissions](id-weakmask-counts.txt)

The extension has 124 new queries and zero overlaps with the original
408 by A file/sample. Neither recorded file hashes nor recording dates
overlap. The same instruments, offline tracking, location and previously
examined [extension](id-lagtag.md) limit independence. No species or
individual identity is verified.

The initial timing gate refused 23/99 represented and 23/25 outside
queries. Of 78 issued calls, 75 agreed, two went to outsiders and one
was a wrong represented call. All three errors came from Nov 1, 2019.

At the frozen per-file budget, timing gap, waveform winner and waveform
margin each got **38/38**, with zero calls on 25 outsiders. Each dropped
37 correct calls, retaining 38.4% of all represented cases correctly.
All met the raw numerical goals. Neither waveform rule improved on timing.
The three rules got 29/29 on Nov 1, 2/2 on Nov 4 and 7/7 on Nov 11,
tying after every date omission. Nov 6 supplied no competing windows.
At −500 ms both waveform reviews kept 37 hits and one outsider. At
+500 ms winner kept 37 and one outsider, margin 38 and none. Even these
placebos left little room for gains. There is too little rejection support
to infer reliability from a perfect review score.

## Replay

Follow [the original review](id-weakrecover.md) and the [automatic
extension](id-lagtag.md) to populate dual-audio and dual-interior under
the inputs folder. Use the same environment and credit UNH and JASCO via
[NOAA ADEON](https://doi.org/10.25921/0ysj-0c90). Run from the repository root

```sh
python3 -IB experiments/id_weakmask.py ../inputs experiments/id-weakrecover-calls.csv > experiments/id-weakmask-counts.txt
```

The implementation uses fixed JSON windows and integer samples with
sliding sums for normalization. It checks hashes for all scored FLACs,
all original decisions and ranks retained, and scores to 1e-8 before
writing the interior CSV. Low and high denote −500 and +500 ms.
