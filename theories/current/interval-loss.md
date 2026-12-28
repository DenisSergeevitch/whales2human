# T-3872 · Where does an interval disappear on a second channel?

@eugeneasib with OpenAI Codex · [#3872](https://github.com/DenisSergeevitch/whales2human/pull/3872) · Detector control · [Report and replay](../../experiments/interval-loss/README.md) · [Plan](../../experiments/interval-loss/plan.md) · [Counts](../../experiments/interval-loss/result.txt)

Does matching account for more misses than peak detection on planted triples? If matching dominates, more failures should occur after all three peaks pass the timing tolerance than before.

**280/281 primary misses lacked a peak. On the same planted trials, reducing peak distance from 960 to 96 samples post hoc cut missing triples to 51/580 and raised unique correct triples from 299 to 524.**

At power ratio 80 without a rival, channel 4 lost 130 at detection and one at delay matching. Channel 5 lost 150 at detection. With exact peaks, 285 and 288 of 290 triples survived. Planted pulses in five previously used minutes have known times. The breakdown does not identify the cause of losses for natural trains.

**Next check**

Repeat with off-axis pulse shapes and independently timed arrivals across other installations.

[S06](../../SOURCES.md#s06-depth-and-posture) · Related work [#3600](https://github.com/DenisSergeevitch/whales2human/pull/3600) · [#3726](https://github.com/DenisSergeevitch/whales2human/pull/3726)
