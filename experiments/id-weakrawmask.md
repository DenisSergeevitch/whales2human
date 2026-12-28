# Hidden seeds still draw wrong calls through ungrouped peaks

[Plan](id-weakrawmask-plan.md) · [all trials](id-weakrawmask-calls.csv) · [subsets and omissions](id-weakrawmask-counts.txt)

The same 286 represented queries were challenged three times using
[weakraw](id-weakraw.md) file thresholds. Removing the correct seed
makes every remaining answer wrong. Winner correlation admitted fewer
errors than negative timing residual in each stream, including after
omitting each date. **Perfect refusal did not transfer to raw peaks.**

| B events | Timing offers | Residual retained | Winner retained | With one remaining seed | Newly unblocked winner errors |
|---|---:|---:|---:|---:|---:|
| Pooled tracks |33|8|0|0|0|
| Top eight per second |37|11|2|2|1|
| All peaks |166|72|8|7|8|

The last two columns describe the retained winner errors. In 220/286
queries only one candidate remained, so a gap to a second surviving
candidate would be undefined. The two sparse errors were both on Oct 30,
2019. One had already passed naturally and one was blocked by competing
timing matches before masking. Dense accepted those same two wrong
assignments and another six, with four total errors on Oct 30 and four
on Nov 5. Oct 31 supplied none. Removing the correct lag activated 164
of the 166 dense offers that had previously been refused.

Sparse (0.7%) and dense (2.8%) met the 5% goal among all trials, but
2/37 and 8/166 of actual timing offers survived. Initial timing refusals
were 253, 249 and 120 respectively. The frozen keys include the current
batch and never refill after masking. Different streams have different
natural coverage. A masked seed leaves its actual waveform intact.
Repeated automatic tracks and shared windows do not establish an
unknown animal's false acceptance rate.

## Replay

Follow [weakraw](id-weakraw.md) for the NOAA ADEON input folders,
environment and original decisions. Credit UNH and JASCO via
[NOAA ADEON](https://doi.org/10.25921/0ysj-0c90). With the scripts and
original CSV in experiments run

```sh
python3 -IB experiments/id_weakrawmask.py ../inputs > experiments/id-weakrawmask-counts.txt
```

The CSV records the two cutoff keys for each timing offer. Residual is
negative distance in seconds. Larger negative sample keys break ties
in favor of earlier queries. The replay verifies all natural quota keys
and [#1631 masked timing totals](id-lagtag-mask.txt).
