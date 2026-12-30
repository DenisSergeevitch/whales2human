# T-4400 · A uniform sound speed gives ten more conditional exclusions

[Parent result](../../theories/current/before-reply.md) · [#4400](https://github.com/DenisSergeevitch/whales2human/pull/4400) · [#4651](https://github.com/DenisSergeevitch/whales2human/pull/4651) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/517f5cb10470509c00d1561bf7054a824a90b415/experiments/earlier-echo-uniform-ray-reply-feasibility/plan.md)

On the same **78 previously measured windows in 33 files on 19 UTC dates**, the uniform 1,500 m/s projection bound excludes **23**, compared with **13** by the published layered bound. The models agree on all 13 layered exclusions and leave 55 open under both. These are necessary-timing exclusions before the parent waveform checks. They concern whether the particular anonymous A pulse could have arrived at B before the first listed B click. The comparison changes both propagation assumptions and the bounding calculation.

| Published layered bound | Uniform excluded | Uniform open |
| --- | ---: | ---: |
| Excluded | 13 | 0 |
| Open | 10 | 55 |

Omitting 15 June 2020, the busiest measurement date, leaves 9 uniform-only exclusions out of 60 windows, with 13 excluded by both. The ten disagreements span six dates. In a descriptive check after scoring, the date contributing the most disagreements is 26 June 2020. Omitting it leaves six disagreements in 63 windows with nine excluded by both. These are deterministic cohort counts with assumed error budgets.

## Where the models disagree

Marginal time is the lower travel-time floor minus the largest allowable gap, in milliseconds. A positive margin excludes. “Path screen” is the already published `clear` field when scored, including the echo-flag and re-pick checks. Passing it does not test the separate padding variant with the new bound. “Order survives” is the published minimum gap greater than 52 ms. The replay prints all measured windows and the whole-day breakdown, including the 55 opportunities open under the uniform model.

| Original window | UTC date | Layered margin | Uniform margin | Path screen | Order survives |
| --- | --- | ---: | ---: | --- | --- |
| train 68 | 2018-12-18 | −28 | +358 | Failed | Yes |
| train 156 | 2019-08-26 | −9 | +103 | Passed | No |
| test 45 | 2020-06-15 | −91 | +3 | Unavailable | Yes |
| test 79 | 2020-06-26 | −118 | +197 | Unavailable | Yes |
| test 89 | 2020-06-26 | −1 | +573 | Passed | Yes |
| test 98 | 2020-06-26 | −12 | +244 | Passed | Yes |
| test 114 | 2020-06-26 | −423 | +94 | Unavailable | Yes |
| test 145 | 2020-07-04 | −78 | +470 | Failed | Yes |
| test 159 | 2020-07-06 | −262 | +30 | Passed | Yes |
| test 162 | 2020-07-06 | −128 | +110 | Failed | Yes |

Four of the ten passed the published path screen, three failed and three have no published clearance. Three passed that screen and retain order under the timestamp allowance. Those three are candidates for direct-path and sound-speed checks. The strongest limitation is the unverified constant-speed and path-assignment premise. A weaker model can leave a window open and a wrong direct-peak choice can change the gap. Even correct timing does not establish listening, an actual response or a new behavior.

## Reproduce the audit

From the repository root run Python 3.11 or later with Git and assertions enabled.

```sh
python -I experiments/earlier-echo-uniform-ray-reply-feasibility/check.py
```

The script reads the checksummed [public summaries](../before-reply/boxes.csv) by Git revision, recounts the published margins and calculates two projection minima for all 1,272 triplets. The score code was committed before the first run in [15bf5d60a05df2c888da96a87673a0724f989d52](https://github.com/SeiOkami/whales2human/commit/15bf5d60a05df2c888da96a87673a0724f989d52). The two routes minimize over the A-elevation and B-height variables in opposite orders and agree on every decision. The largest per-triplet difference in unguarded time on the replay was 4.55 × 10⁻¹³ ms. Expect `Matched both=13 uniform_only=10 layered_only=0 neither=55`. No audio download, new scoring choices or independent encounters enter the comparison.

[S4400](../../SOURCES.md#s4400-earlier-echo-audit) supplies the published measurements by @astandrik with Codex, using @lemonleks and colleagues' catalogue work. The original recordings are [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI. Archive terms apply and separate terms for the derived tables are unclear. No table or recordings are copied. @SeiOkami owns this analysis. Codex derived the projection comparison, implemented and independently checked it, and wrote the report.
