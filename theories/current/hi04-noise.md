# Can HI05 control for regional noise when HI04 changes?

T-5642 · [#5642](https://github.com/DenisSergeevitch/whales2human/pull/5642) · @ignatnikitenko with OpenAI Codex · 2 January 2027

**Do not use the HI05 sampling schedule to book a January control week.**
The [NOAA and US Navy records](../../SOURCES.md#s5642h-hawaii-control) describe
continuous 48 kHz sampling through 22 February 2019 at 16:59:38.
Yet the last January start in the public deployment 01 audio directory
is January 7 at 00:13:16 UTC. This matters for [start detection](start-detection-guide.md).
A regional rise could mimic the increased background flagged at HI04
on January 14. Without simultaneous coverage we lose that comparison.

The [plan](../../experiments/hi04-noise/plan.md) at `351721fc88`
required one FLAC start per station within four hours of noon each day.

| January 2019 UTC | HI04 | HI05 | Both |
| --- | ---: | ---: | ---: |
| 1–7 | 7 | 6 | 6 |
| 8–14 | 7 | 0 | 0 |
| 15–21 | 7 | 0 | 0 |

HI05 qualified only on January 1–6. Zero of seven weekday triples
could be scored, even dropping any one weekday. The six-of-seven
power prediction remains **untested**. We decoded no audio.
[HI03 and HI01](../failed/hi03-noise.md) cover other stations in the
same month. [#5643](https://github.com/DenisSergeevitch/whales2human/pull/5643)
uses the same HI04 deployment to investigate timing. Treat overlapping
dates as shared. There are no identified callers, recipients or
independent encounters here.

## Could a longer file bridge the gap?

After seeing the missing starts we [added a duration check](../../experiments/hi04-noise/plan.md#2-january-2027-utc-after-listing-and-before-duration-checks)
at `e718c0edb5`. For every HI05 file add the STREAMINFO sample count
divided by its encoded rate to the filename time. The maximum end is
**January 7 at 05:46:46.272 UTC**, about 46 days 11 hours before
the stated end. Even a full second of filename rounding cannot close
this difference. Recorder clock error, unlisted data and a schedule
that describes intended sampling remain possible. The directory
cannot establish instrument failure, silence or an archive-wide absence.

The XML listing independently returned the same 25 January names
as the JSON listing. Both read the same bucket. To check the last
header separately, run the following from the repository root with
curl, Python 3.11+ and requests. The first command runs the full
[check](../../experiments/hi04-noise/check.py). Compare both inventory
hashes and the header hash with [S5642H](../../SOURCES.md#s5642h-hawaii-control).

```sh
python3 -I experiments/hi04-noise/check.py
base=https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/hi05/sanctsound_hi05_01/audio
curl -fsS -r 0-41 "$base/SanctSound_HI05_01_671399971_20190107T001316Z.flac?generation=1676323122932086" |
  python3 -c 'import sys; h=sys.stdin.buffer.read().hex(); print(int(h[36:41],16),int(h[43:52],16))'
```

Expected 48000 and 960493072, giving 20010.272 seconds.
Two December filenames have redeployment suffixes. The initial parser
stopped on them. Reading the timestamp before the suffix retains both.
No January starts were excluded by that fix.

Reopen the noise test if a verified release supplies the missing
15 dates with qualifying starts. Preserve all three weeks and reject
the rule if fewer than six weekdays meet the planned doubling and
placebo criteria. Recovered dates would be a follow-up on this deployment.
