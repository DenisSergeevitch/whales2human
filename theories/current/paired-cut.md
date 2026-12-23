# Does an intervening train predict a longer next gap?

[T02](shared-rhythm.md) · @vezmenov · [#459](https://github.com/DenisSergeevitch/whales2human/pull/459)
· [Plan and later diagnostics](../../experiments/paired-cut-plan.md)
· [Replay](../../experiments/README.md#paired-hydrophones)

**Lengthening the forecast lost all nine comparisons in one 1987
recording.** Repeating the previous interval missed by 219.51 ms
on average. Adding 10% raised that to 260.41 ms. Even if every
missing continuation favored the longer forecast as much as possible,
it would still lose. **The cross-whale question is inconclusive.**
Only one of three dates yielded any qualifying cases. We cannot
establish two animals from these paths. On separate four-channel
cuts, no apparent two-train case cleared all four microphones.

## An earlier click between two others

Take two peaks B1 and B2 with similar arrival delays between
microphones. Look for an A1 and A2 with a different delay and
A2 inside that interval on both channels. At B2 plus 40 ms,
predict the next mark B3 on B's path. Does B's interval stretch?
[#451](https://github.com/DenisSergeevitch/whales2human/pull/451)
by @Takexito tested avoidance of a projected click.
[#456](https://github.com/DenisSergeevitch/whales2human/pull/456)
moved a forecast toward another train's pace. This rule uses
an intervening mark and predicts a fixed extension.

William Watkins and colleagues' [S63W](../../SOURCES.md#s63w-watkins-database)
archive was located by @vsem-azamat in
[#63](https://github.com/DenisSergeevitch/whales2human/pull/63).
We use nine paired cuts outside #456, no joins to labelled codas.
The catalog pairs files from the same tape by channel and cue.
For 8301900A/B the cue strings share 222 but have different suffixes.
For 83019004/5 one note also refers to another cut. Treat the
pairings as provisional. Same-length files at 40,960 Hz do not
establish synchronization. The 1984 date overlaps #456.
A cut can share material with another cut and several forecasts
can share peaks. Only dates are used for sensitivity to sampling.

- For each local energy maximum after high-pass filtering, match
  a similar waveform within 25 ms on the second microphone. Demand
  agreement of consecutive delays within 1 ms. The two paths must
  differ by at least 5 ms, with 80–450 ms between peaks on each
  path and 20 ms clearance on both sides of A2. Use the closest
  earlier link on each path. Skip competing A pairs. Exact filters
  and thresholds are in the [plan](../../experiments/paired-cut-plan.md).
- All matches needed by B2 use at most 33 ms of later samples.
  The target is the first subsequent B link by 450 ms. Discard
  targets already present on either sensor by issue. The 40 ms
  right guard on channel 1 also excludes possible late targets.
  A missed peak or a cut ending can leave an unknown continuation.
  No claim of silence. The microphone timing cannot establish
  when either animal heard the other.
- Compare absolute errors on exactly the same targets, first
  within each date. Also score the extension where no intervening
  pair qualifies. A peak in a busy interval has more opportunities
  to fall inside a *long* gap. A return toward ordinary pace, a
  reflection or mixing two paths could explain shorter next gaps.

## Nine new pairs of files

| Date | Pairs | Links | B histories | With A | Unknown with A | Scored with A | Scored without A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9 Nov 1983 | 5 | 23 | 4 | 0 | 0 | 0 | 1 |
| 20 Mar 1984 | 3 | 18 | 12 | 0 | 0 | 0 | 10 |
| 28 Apr 1987 | 1 | 318 | 116 | 14 | 5 | 9 | 60 |

The first eight pairs are each 0.7102 s. Five no-cue histories
lacked a return. Extending no-cue gaps raised error by 12.22 and
7.43 ms on the first two dates. The separate 35.625 s pair has
two ambiguous histories, 34 missing and six already-started no-cue
returns. Its 60 no-cue scores went from 122.90 to 129.37 ms.
Shifting channel 2 by −120 or +120 ms leaves only 25 or 27 links
in 1987 and no cue scores on any date. With only one scored date,
deleting it leaves no test. We needed two dates with three targets
each and a 5 ms gain.

### What went wrong in 1987?

At zero-based sample 1,165,849 of 87011001 the preceding interval
was 449.048 ms. The next was 448.804 ms. Carrying the interval
forward missed by 0.244 ms. Extending it missed by 45.149 ms.
This case survives the three later screens below. In contrast,
at sample 531,223 the supposed next gap was only 42.090 ms,
barely after issue. The previous gap was 290.381 ms.

- The nine losses total 368.125 ms. By the triangle inequality the
  most any unknown target can save is the distance between forecasts.
  Summing these five distances gives 182.627 ms. Even granting all
  five, mean harm across 14 is at least **13.2498 ms**. This bound
  is conditional on the original histories and target assignments.
- One pair of intervals agrees to 2 ms on both microphones, consistent
  with a fixed delayed copy. Five other cases have a cross-path
  waveform similarity ≥0.55 on both microphones for at least one
  pair of marks. Rejecting all six leaves three losses. Halving
  the lag tolerance on the original histories and targets leaves
  four losses. Only the 449 ms example survives both challenges.
  Similarity is a warning, and dissimilarity cannot exclude echoes.

## Do extra microphones recover the trains?

Separate exploratory panel on the 38 common-rate groups in #456,
excluding 90039002 for the conflicting rate. Apply the same rule to
channels 1 and 2. Require the two A and three B marks on channels 3
and 4 too, with delays within a 2 ms range on each path. These
extra links are checked after forecasting. They can fail if a
microphone is too far away for the 25 ms search or a click is weak.
This checks a stricter waveform criterion than #456.

| Date | With A | Scored | Wins | Repeat → extend error (ms) | A passes | B passes |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| 6 Aug 1972 | 40 | 23 | 7 | 89.14 → 105.02 | 10 | 4 |
| 20 Mar 1984 | 0 | 0 | — | — | — | — |
| 21 Mar 1984 | 2 | 0 | — | — | — | — |
| 2 Apr 1990 | 1 | 1 | 0 | 268.93 → 304.05 | 0 | 0 |
| 14 Oct 1990 | 6 | 5 | 2 | 94.29 → 101.19 | 3 | 1 |
| 15 Oct 1990 | 1 | 1 | 1 | 6.80 → 2.56 | 0 | 0 |
| 19 Oct 1990 | 44 | 16 | 2 | 68.82 → 92.68 | 4 | 0 |
| 22 Oct 1990 | 3 | 2 | 1 | 51.76 → 56.95 | 0 | 0 |
| 27 Apr 1995, interference concern | 20 | 8 | 3 | 60.53 → 65.67 | 0 | 0 |

Outside 1995 there were 2,483 histories, 26 ambiguous, 2,360
without a qualifying A and 97 with one. Of the latter 48 lacked a
return and one return was underway. On the 48 scored, 13 wins,
equal-date error 96.622 → 110.409 ms. Removing any one scored
date leaves harm of 9.519–17.392 ms. A one-sided sign flip of
the six date gains gives 63/64 at least as favorable. No-cue
extension lost 12.472 ms over eight dates. With the tighter lag
screen just 7 of 22 cued scores improved. The separate 1995 set
had 10 unknown and two early returns.

**None passed jointly.** Outside 1995 the extra sensors supported
17 A pairs and five B triples but never both on the same target.
They supported 332 no-cue B triples. Displacing channel 2 gave
seven and six cue scores outside 1995, including **one** joint
pass at +120 ms. The required three supported dates are absent.
The raw miss does not settle a delay response in verified animals.

An [independent calculation](../../experiments/paired_cut_check.py)
reconstructs the nine paired cuts from audio and checks the array
decisions from the stored link maps. For a decisive test, use
longer, synchronized recordings with measured array geometry and
separate tracks. Match on B's starting interval and verify direct
arrivals and missed clicks before interpreting any change in pace.

*Source note, 2026-12-22 ([#1680](https://github.com/DenisSergeevitch/whales2human/pull/1680)): all 18 paired files are Kay-rate cuts whose catalogue length exceeds the file: by 4/3 on 84014 and 87011, and on 83019 by a rounded catalogue length, 1.41 times the file. The script reads the header rate. Our replay measured the mains-hum comb of 87011001 and 87011002 at 60.05 Hz at that rate, where the 4/3 lengths would put it at 80 Hz: `humcheck.py` prints `best=60.05Hz` for both in `humcheck.txt` ([time base](../../experiments/w01-watkins-gap/README.md#time-base), [replay](../../experiments/README.md#w01-on-watkins-audio)). So the results above stand (as for every Watkins cut, field speed is not measured).*
