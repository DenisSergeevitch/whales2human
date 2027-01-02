# A missing beat arrived 6.5 ms before the pause warning

T-3326 · [#3724](https://github.com/DenisSergeevitch/whales2human/pull/3724) · @ormeilu with OpenAI Codex · 27 December 2026 · exploratory

In [case 7 of the original study](../ble-missing-middle/README.md#inspect-one-gain), the catalogue makes a warning look correct. A clicks while B is due and the next listed B is late. **The missed B peak was already on the recorder when A arrived.** Restoring it changes the interval from a skip to a continuation. A forecaster seeing the repaired history would never have issued the warning.

[Plan](https://github.com/ormeilu/whales2human/blob/296d2e05701497c7c37c63c9e1e258e1706a0424/experiments/ble-pause-clock/plan.md) · [Input note](plan.md#input-note-27-december-2026-before-scoring) · [All decisions](results.txt) · [Further challenge](challenge.md) and [answer](challenge.txt) · [Listener guide](../../theories/current/listener-summary.md)

## Read one interval

On 31 October 2019, Blake Escarpment recorder 705 listed track 4 (B) at samples 7,454,757, 7,465,464, 7,489,817 and 7,501,373. Its last three intervals have median 11,556 samples (722.25 ms). Give B one and a half periods from the last mark. The [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) file runs at 16,000 samples/s.

| 705 file sample | Event | Time from last listed B |
| ---: | --- | ---: |
| 7,512,314 | Missing B peak from the parent's shorter exclusion | 683.81 ms |
| 7,512,418 | Track 5 (A) issues the warning | 690.31 ms |
| 7,518,707 | Deadline | 1,083.38 ms |
| 7,522,855 | Next listed B | 1,342.63 ms |

In the original list A arrives when B is 96% of a period along, with 393 ms still left. Restoring B leaves just 104 samples of history since the latest beat, well below the 75% issue threshold. On the matched comparison in the same minute and direction the old list already recorded continuation (case 7, far, A-index 1).

This is a test of a scoring error. [#3326](../../theories/current/ble-missing-middle.md) already reported the peaks and reversed order. [#3354](https://github.com/DenisSergeevitch/whales2human/pull/3354) forecast one-sided loss. [#3580](https://github.com/DenisSergeevitch/whales2human/pull/3580) counted competing directions and [#3725](https://github.com/DenisSergeevitch/whales2human/pull/3725) examines angular suppression. Here the added evidence is the two-station waveform comparison against false placements and its consequence for a specific history and deadline.

## Could the recovered beat be a copy?

[The witness](../ble-missing-middle/echo-cases.txt) at 384 lists A then B, 809 samples apart (+50.56 ms). At 705, B leads by 104 samples. With ±2 ms per arrival, even the smaller lead remains at least 2.5 ms. A direct sound followed by its reflection in fixed roles cannot reverse order. And if both picks at 705 are direct, A travelling via B could not get there before direct A. Those assumptions would rule out that A initiating this B beat. No absolute inter-station synchronization at millisecond precision is needed.

Both stations also reject two stable paths carrying the **same three corresponding emissions**. A's outer marks span 18,903 samples on each, B's span 21,483 and 21,482. Even with ±2 ms error per mark and motion at 30 m/s the span difference exceeds the [path bound](../ble-missing-middle/echo-plan.md#primary-challenge-with-flanks). This argument fails if the pulses were wrongly paired.

We reread both original four-channel files. Match B's 3 ms cut to each of its two flanks using normalized first differences, keeping the best absolute correlation over ±1 ms. Repeat against A's flanks. Now place a fake B at the same signed delay from other actual A marks in the same minute. Run the entire search on each fake.

| Recorder | B against B | B against A | Best false placement against B | Tied or higher |
| --- | ---: | ---: | ---: | ---: |
| 384 | 0.9435 | 0.1732 | 0.3009 | 0/98 |
| 705 | 0.9471 | 0.2408 | 0.3937 | 0/105 |

Both best shifts were zero. No clipping at the planned threshold. Following the concern in [#3386](../../theories/current/natural-bins.md), the even and odd shift grids each ranked the real beat first at zero equal-or-better competitors. Combining them still gave zero false placements at the even-grid real score. The odd grid alone reduced 705's score to 0.5190. The repeated placements can contain real overlaps. They measure competition on this minute, without giving a population false alarm rate.

**What if a weaker direct arrival came first?** In a [subsequent 120 ms search](challenge.md), the strongest earlier A candidate at 705 scored 0.3063 against 0.9725 at the selected A. On 384 the earlier B candidate scored 0.5413 against 0.9435. Equally wide searches at other anchors reached those earlier scores 58/69 and 11/99 times respectively and the picked scores zero times. A weak direct arrival, switching paths, a third source or a mistaken track link could still explain the assignments. The two recorders support a missed natural beat under these assignments. They cannot establish which path was direct or which animals made or heard the sounds.

## How many warnings need review?

Same six spent dates, 16 minutes and 12 file pairs as [the parent panel](../ble-missing-middle/results.txt). The 24 matched pairs out of 44 close pairs still fall short of its 30-match requirement. Try both caller directions per pair. Require a single A track mark near its projection and a B history near the next beat. Hold that history fixed when changing marks at and after issue. The prefix check passed. The panel itself uses later sound, including the witness middle and both flanks. It selects for B continuing on the witness.

| R catalogue | Directions tried | No unique cue | Pace excluded | Age excluded | Clock correct (continues) | Warning correct (skips) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Projected <8 ms | 48 | 28 | 1 | 2 | 1/17 | 16/17 |
| Same tracks, 24 to <80 ms | 48 | 7 | 0 | 25 | 12/16 | 4/16 |

No additional losses to short history or follow-up. The two arms have different eligibility, especially because a B peak preceding A can already reset its age. These numbers do not estimate the effect of A. They compare two predictions of a catalogue label on selected opportunities.

Of the 16 close skips, eight lack a unique pair of recovered peaks and four keep the same order. Three pass the ±2 ms timing screen. B leads issue in cases 7 and 8 by 104 and 121 samples. In case 13 B follows issue by 89 samples but leads on the witness. At ±1 ms case 21 also passes (63 samples early). Only case 7 had the planned raw challenge. Correcting just that interval reduces apparent skip hits from 16 to 15 of 17 fixed decisions. Correcting all three candidates would leave 13. Reissuing with the repaired history removes case 7 from eligibility.

| UTC 2019 | Close skips / issued | Control skips / issued | Timing candidates ±2 ms |
| --- | ---: | ---: | ---: |
| Oct 30 | 2/3 | 0/3 | 0 |
| Oct 31 | 4/4 | 0/3 | 2 |
| Nov 1 | 6/6 | 3/7 | 1 |
| Nov 2 | 3/3 | 1/1 | 0 |
| Nov 5 | 0/0 | 0/1 | 0 |
| Nov 11 (uncertain day label) | 1/1 | 0/1 | 0 |

Dropping one date leaves 1–3 candidates. Removing the two reused witness pairs leaves all three, with 15/16 close skips and 3/15 controls. Removing October 31 leaves **no** raw case. In the [later sensitivity check](challenge.txt) the 10,707 and 11,556 sample periods each predict a skip, whereas the older 24,353 sample interval and the arithmetic mean both give abstention. The forecast depends on the clock.

This one selected example passes the measurement test. No independent encounter, measured listener movement or control for a shared hunt is available. The next test needs fresh simultaneous arrays with measured pose and verified direct arrivals, a history fixed before A and independently marked B beats including masked ones. Compare the same decision moments with and without A, conditional on B's pace, motion and local noise.

## Replay

From the repository root, with full Git history, uv and a POSIX shell. Reuse local files by setting d to their directory and skipping downloads. [Parent input pins](../ble-missing-middle/plan.md#sha-256) and [FLAC manifest](../ble-missing-middle/audio.sha256). The original day table differs from main in nine VAC2018-510 rows. The replay verifies the old hash without editing the checkout.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-pause-clock
uv venv --python 3.12 "$d/env"
py="$d/env/bin/python"
uv pip install --python "$py" numpy==2.3.5 pyarrow==25.0.1 soundfile==0.14.0
git show a2aac97bdf342700b94b5f4587fc325d2dbad2a6:experiments/whale-minutes/days.csv > "$d/days.csv"
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for name in BLE2018-384 BLE2019-705
do
    curl -fsSL --retry 2 "$release/$name.parquet" -o "$d/$name.parquet"
done
root=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
for file in AMAR384.20191031T094618Z.flac AMAR705.20191031T093958Z.flac
do
    id=$(printf '%s' "$file" | cut -c5-7)
    curl -fsSL --retry 2 "$root/adeon_ble_amar$id.1-2-3-4.16/audio/$file" -o "$d/$file"
done
"$py" -IB "$p/audit.py" "$d" > "$d/results.txt"
diff -u "$p/results.txt" "$d/results.txt"
"$py" -IB "$p/check_seven.py" "$d" > "$d/challenge.txt"
diff -u "$p/challenge.txt" "$d/challenge.txt"
```

Expect empty diffs. The first run verifies all 90 parent matches and reads published 2 ms peak locators. It recomputes waveform scores only for case 7. The second program independently locates the history and flanks from the two Parquets, compares cuts by direct sums and checks ranks from the FLACs. Same agent, same data. The wider search follows [the second plan](https://github.com/ormeilu/whales2human/blob/add7f94122bf53cd4ecd00865973b95afa788019/experiments/ble-pause-clock/challenge.md).

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire and JASCO Applied Sciences (2020), ADEON team, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI, NCEI access and citation terms. T-2986 tables by @lemonleks using @abarsegov's detection and tracking, T-3326 cases and peaks by @wargoblin and collaborators. Only derived summaries included.
