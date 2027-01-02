# Do two listening directions turn similarly at the same Blake coda more than at different codas in one recording?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198), [#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112), [#4260](https://github.com/DenisSergeevitch/whales2human/pull/4260) and the [question guide](../../theories/current/listener-summary.md).

#3198 tests a shared mean turn toward the caller. Agreement among directions at the same moment could persist if the sign changes across moments. The rival is shared geometry and repeated measurement of persistent headings. This is a retrospective test of co-movement in the scored tracks, not a causal forecast.

Use every `coda` row in score-courses.csv. Within recorder and recording, group by exact printed first. As in #3198 the score for a presumed listener is cosine of travel toward caller over the minute after the coda end, less 0.3 times that over the preceding minute, using smoothed positions on a 2 s grid. Parent separation, tracking and event screens stand. No individual identity, exact arrival or response latency is established.

For each coda with at least two rows average the absolute score difference over unordered row pairs separated by at least 15° in circular bearing (the parent’s caller separation applied between tracks). For the same coda compare to all cross pairs between its rows and rows of other multirow codas in that recording, also separated by at least 15°, with printed moments at least 142 s apart (two ±70 s footprints and one grid step). A coda needs a pair on each side. Average cross minus simultaneous differences equally by eligible coda, then equally by recording, then equally by UTC recording-start date. Repeat allowing all distinct coda times at any separation in time only. Require positive primary difference and positive on every date omission with at least three supporting dates. Less support is inconclusive. Check pair totals and differences using an ordered join. Print date contributions, exclusions and an opposing example if present. This compares co-directionality, not caller-specific hearing. Simultaneous tracks may share environmental causes or even a source.

## Reproduction

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO via NOAA, detector by @abarsegov, tracks by @lemonleks) via @sergey-nechaev and @lemonleks’s #3198 score-courses.csv. Compare simultaneous course agreement to other coda moments. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [coda-answer/scored/score-courses.csv](../coda-answer/scored/score-courses.csv), SHA-256 `bb5d78dc9bd22a8f4dc6f504a54ec2974806aa225431df607ca7c44ee0d8b9d7`

From the repository root run `python3 -I experiments/course-together/analysis.py` with Python 3.11 and the standard library. No manual selection.
