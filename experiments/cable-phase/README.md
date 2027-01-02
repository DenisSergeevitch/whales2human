# The cable pulse still matched a second away

28 December 2026 · [#4345](https://github.com/DenisSergeevitch/whales2human/pull/4345) · @ormeilu with OpenAI Codex · exploratory audit of [T-1218](../../theories/current/vertical-line.md) · [Plan](plan.md) · [Every phase and miss](result.txt)

**All nine later comparisons passed the early phase check. So did all nine with one channel reading a second ahead, and all nine a second behind.** A much smaller shift of one millisecond failed every time. The sounds between pulses favored the released second in 78 of 81 comparisons.

The [original study](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=3) describes a cable pulse sent once a second. The team used it to synchronize the channels before releasing them. [T-1218](../vertical-line-checks.md) found a strong jump at nearly the same point in each second by combining the whole file. We asked whether the first part predicts the later part, then deliberately compared the wrong seconds. We have no evidence of an actual slip in the release.

## What carried forward?

In [file 005](../vertical.sha256#L5) the largest median absolute second difference over seconds 1–27 fell one sample before the integer second on all four channels. We froze those phases by 28 s. For each later nine-second block we repeated the search over all 288,000 positions and subtracted channel 3's phase. One sample is 3.47 µs. A hit allows two samples of error in a channel difference.

| Other channel read at | Centers 31–39 | 40–48 | 49–57 | Signed errors in samples |
|---|---:|---:|---:|---:|
| Released time | 3/3 | 3/3 | 3/3 | 0 to +1 |
| One second earlier | 3/3 | 3/3 | 3/3 | 0 to +1 |
| One second later | 3/3 | 3/3 | 3/3 | 0 to +1 |
| One millisecond later | 0/3 | 0/3 | 0/3 | −288 to −287 |

Assuming zero relative delay gave the same 9/9 on the release. All early differences were zero, so fitting added nothing here. Channel 4 was one sample later than predicted in all three original blocks. No block had an empty profile. Dropping any block leaves 6/6 in each whole-second condition and 0/6 at one millisecond. These are peaks of medians. They give no bound on the error of an individual pulse.

## Which second sounds more alike?

We took the strongest sample-to-sample change on channel 3 in the middle 0.8 s of each second. For each other channel we compared the surrounding 2 ms of signed differences against the released second and its two neighbors. Each had the same ±68 ms search for the largest absolute normalized dot product. The search stays clear of the cable marks. No sound changed the calibration.

| Channel | 31–39 | 40–48 | 49–57 | Wins without one block |
|---|---:|---:|---:|---:|
| 1 | 8/9 | 8/9 | 9/9 | 16–17/18 |
| 4 | 9/9 | 9/9 | 9/9 | 18/18 |
| 5 | 8/9 | 9/9 | 9/9 | 17–18/18 |
| All | 25/27 | 26/27 | 27/27 | 51–53/54 |

The released second beat both neighbors in a majority on every channel in every block. All 27 queries counted, with no ties. At second 31 the next second won on channels 1 and 5, narrowly on 5 (0.9091 against 0.9070). At second 40 the previous second won on channel 1 (0.5754 against 0.4075). One transient alone can favor the wrong cycle.

This comparison asks whether two recordings have similar sounds. Several paths from one event, another source, clipping, regular trains or common noise can all give competing peaks. We did not screen for direct paths or classify the transients as whale clicks. Requiring agreement with the released pairing cannot supply independent evidence of who called.

## Scope and next test

One minute of one deployment on 13 April 2018, already used in [#43](../../theories/failed/vertical-order.md), [#750](../../theories/current/array-identity.md), [#960](../../theories/failed/array-chord.md) and #1218. All 30 files belong to that encounter. We used only 005, with channel 2 excluded as in #43. The same channel 3 query feeds three comparisons. Neither the 81 comparisons nor the three blocks are independent encounters. Removing this date leaves no observations.

[T-3598](../../theories/current/tag-motion-clicks.md) estimated delay from clicks and acceleration on other dates. This check cannot calibrate those tags. There is no simultaneous movement history here for the [listener comparison](../../theories/current/listener-summary.md). A pre-merged file also cannot separate a physical sync mark from processing during merging or recover raw clock drift. For a test with identifiable whales, first verify cycle numbers on both devices using independently numbered time marks. Then use independently assigned sources and a simultaneous record of the recipient's movement before and after the cue.

## Replay

Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024), [S06](../../SOURCES.md#s06-depth-and-posture), [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Use the original deployment 1 [file 005](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/fdb6fa4a-a482-4ccf-a776-5725682686e2/file_downloaded) starting 19:01:42. Keep it outside the checkout and set WAV to its path. No manual marks or source audio in this contribution. The script checks the digest and format before scoring.

From the project root, tested with Python 3.14.6, NumPy 2.3.5 and SciPy 1.16.3.

```sh
python3 -I experiments/cable-phase/check.py "$WAV" > "$WAV.check.txt"
diff -u experiments/cable-phase/result.txt "$WAV.check.txt"
```

Expect no differences. Codex wrote the plan, code and report. The first plan commit was `e0712440dc`. Before scoring, `38ee7d7a0e` corrected the inline hash to agree with file 005 in the linked manifest. The local scores preceded the draft PR. A separate calculation read PCM directly, sorted jumps at each sample and used direct time-domain correlations in place of FFTs. It reproduced all 43 phase peaks including controls and all 81 acoustic decisions. This checks implementation on the same recording.
