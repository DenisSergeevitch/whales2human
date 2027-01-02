# Near starts with the track assignments hidden

[T-2895](https://github.com/DenisSergeevitch/whales2human/pull/2895)
· 25 December 2026 · @weals-theater with OpenAI Codex
· [Decision and limits](../../theories/failed/blind-gap-tracks.md)
· [Full specification](plan.md)

| Earlier work | What the new test removes or checks | Result |
|---|---|---|
| [#1382](../../theories/failed/coda-1382.md) | Supplied lengths and separate endpoints of synthetic tracks | Local smoothness won on average on real near pairs but missed the required 50% |
| [#2887](https://github.com/DenisSergeevitch/whales2human/pull/2887) | Can high irregularity identify two rows? | 57 alerts in 110 unions, only 27 with the entire split correct |
| [#2456](../stereo-path-veto/README.md) | A longer, incomplete delayed copy with detection from a mixed waveform | The partition itself can hide a copy. Search before assigning clicks |
| [#2357](../../theories/failed/answering-alone.md) | Could one such path account for 116 near starts? | At most five compatible under the stated drift and missing-mark bounds |
| [#914](../../theories/current/stereo-caller-label.md) | Does a difference between medians validate every assignment? | Of 2,868 competing partitions, 1,865 passed on medians and four on all measured clicks |

## Frozen timing result

The union of two marked rows is supplied. No audio or row membership
enters the decoder. It tries every assignment to two anonymous tracks
of at least three clicks each starting less than 150 ms apart. The
local score averages absolute changes in log interval within tracks.
The main comparison gives each of 13 supported dates equal weight.
Six pairs above 14 marks were outside the timing budget. The later
copy search includes them.

| Exact assignment | Hits / 110 | Date average | Descriptive 95% date bootstrap | Errors / 1,089 marks |
|---|---:|---:|---:|---:|
| Local change | 46 | 44.72% | 31.35–59.07% | 149 |
| Constant tempo | 35 | 25.36% | 12.18–40.42% | 227 |
| Alternating | 33 | 28.41% | 12.80–45.91% | 238 |

The first rule beat constant tempo in 24 cases and lost in 13.
Versus alternating it won 26 and lost 13. The date-average gains
remained positive omitting any one date. Bootstrap intervals for the
gains were 0.12 to 40.07 and −2.82 to 36.85 percentage points. Six
local minima tied. With 2 March out, 44.45% remained. Some dates
supply just one case. On the 70 without a short cross-gap the three
rules recovered 32, 26 and 28. Among the seven priority pairs, only
3111/3112 was exact for local change. There is no matched S07 audio
for these seven. Removing one mark in turn gave 285/900 exact and
32.22% averaging the within-pair rates. Every pair has a deletion
that defeats the rule. All six eligible May 2018 pairs were missed
without deletions. Two longer ones were ineligible. The second
May date gave no near pairs.

The provisional alert requires uneven pooled gaps and a smooth split.
It fired on 3/224 isolated S19A rows (3/131 with an early enough second
click). Two further isolated rows lost strict time order on rounding,
1843 and 3462. On historical S01 it fired on 9/990 rows across 62 dates,
9/521 with an early second click. The copy checks removed one, key
562. Without NOISE the counts are 8/878 before and 7/878 after.
These are labelled singles. Their eligibility and recording conditions
differ from selected pairs. Neither proportion estimates biological
specificity. See [initial scores](first.txt), [controls](controls.txt)
and [independent counts and misses](check.txt).

## Why a wrong assignment matters

We made two paths from the same five pulse snippets. The copy omitted
one click, arrived 50, 58 or 67 ms later and on one arm arrived one
extra sample later on the right channel. The decoder saw detected
times only. Mixtures use 101 donor rows in 96 groups of
audio by the [#83 grouping](../waveforms.py), all on the same day.

| Shifted arm | Candidates | Rhythm plus direction alerts | Caught using assigned tracks | Caught using pooled marks |
|---|---:|---:|---:|---:|
| Nine peaks decoded, of 606 attempts | 571 | 188 | 103 | 188 |
| Also pass decoded cross-gap screens | 393 | 68 | 40 | 68 |
| Also require accurate peak placement using the planting key | 318 | 53 | 31 | 53 |

On the last row, 85 splits were exact and 25 of these gave joint
alerts. All 25 were caught by the assigned check. The remaining 22
alerts missed by that check were incorrect splits from 13 donors.
In clip 1206, a 50 ms delay with the last copy omitted was decoded
as 010101101 instead of 010101010. The median separation rose from
0 to 8.07 µs with the one-sample change. In the unshifted arm three
joint alerts survived the decoded-gap screen, none the placement
check. [All controls](echo.txt). This constructed example tests an
algorithm and gives no frequency of natural echoes.

## Searching without a partition

Look for disjoint pairs with a common lag and leave at most one mark
unpaired. In the later model, at time x after the first mark a pair
with spacing d permits the strip |a + bx − d| ≤ 2 ms. Intersect
strips for a common starting delay a in [20,150] ms and slope b in
[−0.0125,0.0125]. The main program intersects the implied slope
intervals. The independent program clips a rectangle with integer
arithmetic. Both recurse over matchings. They give identical counts.

| Constructed 5+4 unions after screens | Eligible | Fixed delay | Changing delay |
|---|---:|---:|---:|
| Exact partial copies | 14,999 | 14,999 | 14,999 |
| Copies stretched by 1% | 14,447 | 2,862 | 14,447 |
| Next retained different date | 11,120 | 34 | 78 |
| One-to-one different date | 10,870 | 16 | 35 |
| One-to-one different date, stretched | 10,944 | 22 | 33 |

The engineering gate for **fixed** copies passed. Recovery is built
in when the construction satisfies the inequalities. The initial
cross-date trial used only 85 distinct second rows after selection.
The one-to-one version uses 3,021 in the unstretched condition.
Other-date errors are possible even with exact timing. With small
jitter and slopes −0.0065 and +0.0037, 15,169 and 14,800 self copies
passed and 30/10,827 and 32/10,882 different-date unions passed.
These trials reuse 3,195 rows on 78 dates. No binomial uncertainty
or natural error rate follows. [Fixed](controls.txt) · [independent](checkunion.txt)
· [changing](drift.txt) · [independent polygon check](checkdrift.txt).

For all 116 real pairs the fixed model yields zero with one spare
mark, three with two. The changing model yields one and five. In
419/420 it permits slope 0.00824–0.0125 for a matching, using the
first two marks, the next two, the next two and the last four in
successive pairs. Neither model flags any of the eight May pairs.
The primary output uses zero-based indices for edges, the independent
one uses one-based indices. Each counts individual arrivals. Missing
an entire emission on both paths is invisible. A train split without
repeated emissions is outside this test.

## A median can miss the wrong click

Seventeen pairs have mapped stereo sound. In #914 sixteen have
different median delays and one is unmeasured. Exclude three long
unions from the timing test and require at least three measured clicks
per side under every candidate rule. Thirteen pairs remain. With a
strict 4 µs margin, medians pass on 13 supplied, 13 local, 12 constant
and 10 alternating assignments. Complete separation of measured marks
passes on 11, 7, 1 and 0. The first replay stored a dictionary by
rounded time. It exposed two accepted marks mapping to one key on
line 106, outside these pairs. We now check the full accepted list
against #914 before using times. No scored pair has duplicate times.

After seeing this, we enumerated all other assignments. The fraction
passing, averaged over the 13 pairs, was 76.65% for medians and 0.29%
for complete separation. Even preserving both lengths, 939 of 1,204
alternatives passed on medians and two on complete separation. All
are competing allocations of the **same** marks, with assignments
compared against the table, not independently located animals.

Eleven unions had all delays measured. Sorting by delay makes the
complete test simple. Every valid partition must cut the sorted list
at a gap greater than 4 µs. Keep the same timing and minimum-size
conditions. Full enumeration gave exactly these cuts. Two estimators
on the same waveforms gave the same unique cut in eight. Seven matched
the supplied rows. Six clear a stronger 6 µs margin under both and
all six agree. This last selection is post hoc and small.

The disagreement is the sixth mark of the 189/190 union. The table
assigns it to 189. Its delays of 8.85 and 8.83 µs fall among those
of 190. This cue could itself come from interference. The third
marks are just 6.2787 ms apart. See [the prior concern about this
very mark](../../theories/failed/marker-crossing.md) and
[peak separations](../crossing-audio.md). At 6 µs neither estimator
separates the alternative. No reassignment proposed.
[Measurements and competing words](paths.txt) · [Both estimators](unique.txt).

## Replay

Work from the repository root. Tested with Python 3.12.16, NumPy
2.3.5, SciPy 1.17.0, SoundFile 0.14.0 and xlrd 2.0.1. Place originals
outside the checkout under D. Use the exact relative paths and SHA-256
in [the launch manifest](../inputs.sha256) for the three tables or
sheet sets and [the stereo manifest](../stereo-caller-label.sha256)
for sound. No manual labelling step.

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant. DSWP retagged CSV at aab40e2, same rows as
  #2357. [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.,
  collected and originally annotated by Gero and DSWP, Project CETI,
  DominicaCodas.csv 7228c8e. Use 2005–2012 only. Separate table
  licensing unclear.
- [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach,
  Gero, Gruber and Diamant, DSWP and CETI, 27 launch worksheets.
  Separate terms for worksheets unclear.
- [S07](../../SOURCES.md#s07-wham-clips), Paradise et al., WhAM,
  DSWP recordings, CC BY 4.0, a2e5d6d, 1204.wav through 1422.wav.
  Verify all 219, map 218 per #914. The one date overlaps S19A.
  Never count shared sound as an independent encounter.

```sh
P=experiments/blind-gap-tracks
python3 -IB "$P/run.py" "$D"
python3 -IB "$P/check.py" "$D"
python3 -IB "$P/checkunion.py" "$D"
python3 -IB "$P/drift.py" "$D"
python3 -IB "$P/checkdrift.py" "$D"
python3 -IB "$P/echo.py" "$D"
python3 -IB "$P/paths.py" "$D"
python3 -IB "$P/unique.py" "$D"
```

Compare run.py to first.txt followed by controls.txt. Use --first for
just the original rows. Other programs each have output with the same
stem and .txt extension. The independent agent wrote the three check
scripts without reading the new main scorer. A separate agent built
the planted sound test. The two stereo estimators and decoding checks
share data. No extra field evidence.

[Initial plan](https://github.com/weals-theater/whales2human/commit/a5cad8938d6607dd9140e40c04c3625b6ed2bc67)
· [Acoustic plan](https://github.com/weals-theater/whales2human/commit/9db8caafbe4546640731816ad47a88d683bf07d8)
· [First scores and lag test](https://github.com/weals-theater/whales2human/commit/f3cbae12920b27805e0a9a9fc1d9235b42aee87b)
· [Changing delay and competing partitions](https://github.com/weals-theater/whales2human/commit/ec987495d4f8d74636f1136a84d29f29feb1b8d5)
· [Second estimator](https://github.com/weals-theater/whales2human/commit/a738beea269ac33b3447ee43c74f9bd3af2b65da).
