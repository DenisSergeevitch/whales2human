# Which tag wearer could have made this click?

T02 · local methods prototype · 2 January 2027 · @maximlafe with Codex

**No field identities recovered.** A marked click can be consistent
with the estimated mouth position of A or B. Under simulated timing
and geometry, stereo delays rejected 24 of 24 planar reflections that
the inter-tag sign assigned to B. A copy with B's exact path delays
can still defeat the geometry test. The timing, direction and shape
measurements alone cannot prove a particular animal made the sound.

[Plan](PLAN.md) · [all cases](results.txt) · [stress plan](stress-plan.md) ·
[stress results](stress.txt) · [source limits](../../theories/current/two-tag-labels.md)

## Run offline

Python 3.12 with NumPy 2.6.0 and soundfile 0.14.0. Use a new directory
name for every demo. The files are generated examples. No playback needed.

~~~sh
python3 -m pip install -r ../clock-step/requirements.txt
python3 check.py
python3 demo.py B example-B
python3 demo.py inverted_B example-echo
python3 attribute.py example-B/A.wav example-B/B.wav example-B/config.json
~~~

For a real candidate supply two 60 kHz stereo WAV or FLAC files and a
JSON file with the same keys as the demo. This is a classifier of an
already marked candidate. It does not find every click in raw audio.
Use zero-based sample marks on channel 0 of each file, within 12 samples
of the intended peak. Supply unbroken data at least 12050 samples before
and 50 after each mark. The output is offline and uses no later event.

* Provide independent, contemporaneous coordinates in metres in the
  same 3D frame for receivers A0, A1, B0, B1 in that order, then mouths
  A, B. The code assumes straight paths, known speed in m/s and fixed
  channel order. It estimates directional differences within each
  stereo pair. These alone cannot yield a unique 3D bearing.
* Add b_to_a_samples to B times to obtain A times. clock_bound_samples
  covers residual relative clock uncertainty at this instant. Supply a
  new calibration after gaps, drift or a clock change. Do not set these
  fields from the candidate itself. The 6-sample inter-tag and 1.5-sample
  directional margins assume calibrated receiver positions and delays.
  No field calibration for these tolerances was established.
* history_complete requires verified earlier coverage. Site labels use
  matching geometry within the allowed timing uncertainty and an
  18–200 ms earlier-copy check. A compatible site is a hypothesis.
  Reporting caller also requires four independent attestations.
  wearers_verified covers both attachments. direct_paths_verified
  requires independent checks for masking, competing peaks, clipping
  and reflections. other_sources_excluded needs external constraints
  on additional animals. calibration_verified covers clock, positions,
  sound speed and channel delays within tolerance. Leave these false
  for unknown conditions. Software cannot verify the attestations.
* delay_only and geometry_only are comparisons before filtering. site
  is the remaining candidate or absent. previous gives lag in samples
  and correlation for the strongest earlier match on A0 and B0.
  possible_copy withholds credit. It cannot certify a reflection.
  A null caller means abstain. A conditional assignment is local to
  the two wearers in this encounter. No persistent ID or listener
  behavior can be inferred.

## What failed?

Each row below has 24 synthetic repeats. A and B here denote possible
source sites. The synthetic direct B case can also represent an altered
secondary path with the same observations. See the [per-case table](results/synthetic.csv).

| Candidate after A | Delay sign | Geometry | With earlier-copy check |
|---|---|---|---|
| Ordinary A or ordinary B (24 each) | 24 each correct | 24 each correct | 24 each correct |
| Planar wall reflection of A | 24 B | 0 B | 0 B |
| Third source opposite B's orientation | 24 B | 0 B | 0 B |
| Third source midway | 0 assigned | 0 assigned | 0 assigned |
| Same source delayed at A | 24 A | 24 A | 0 assigned |
| Artificial copy sent with B delays, each polarity | 24 B each | 24 B each | 0 B each |
| Actual B in simulation repeating A exactly | 24 B | 24 B | 0 B |
| Copy with predecessor 230 ms earlier | 24 B | 24 B | 24 B |
| Copy with predecessor at 2.5% amplitude | 24 B | 24 B | 24 B |
| Different waveform sent with B delays | 24 B | 24 B | 24 B |

A genuine B repeating A and a constructed replay at B give identical
four-channel arrays. The [checks](check.py) compare them sample by
sample. No deterministic classifier of those arrays can separate them.
Changing the two marks in opposite directions by 10 samples retained
the ordinary site in 96/96 [mark checks](results/marks.csv).

## Reused shapes and sensitivity

S04, Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), DSWP.
[Paper](https://doi.org/10.1038/s41598-025-97009-z) ·
[Archive](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) ·
[Input hashes](../clock-step/audio.sha256) · [prior work](https://github.com/DenisSergeevitch/whales2human/pull/749).
Only sw140a 15 and 16 and sw140b 19 and 21 on one previously studied
date, 20 May 2018. No audio redistributed. Rights remain with the
original providers. The 48 high-contrast templates can include other
sounds. The channels, delays, geometry, reverberation and labels in
these tests are artificial. The original two pairs were mono per tag,
so the direction check abstained on both. No independent test date.

In the [first transfer](results/shapes.csv), B survived in 47/48
ordinary cases. No inverted replay survived. One weak cross-tag match
in each group failed before the copy check. On [degraded copies](results/degraded.csv)
the table counts surviving B sites out of 48 for each condition.

| Earlier amplitude relative to test | Exact inverted copy | Smoothed copy | Two-path smear | Different snippet as B |
|---|---:|---:|---:|---:|
| 100% | 0 | 0 | 11 | 36 |
| 30% | 0 | 2 | 17 | 38 |
| 10% | 26 | 28 | 40 | 43 |
| 3% | 47 | 47 | 46 | 46 |

A surviving B is an error in the first three columns and intended in
the last. At full level 10 distinct snippets hit the copy veto and
two failed waveform matching. Repeated inputs are dependent. These
are sensitivity counts, with no estimate of real error rates.

## Reproduce

~~~sh
python3 replay.py new-output /path/to/FLACs > new-summary.txt
python3 stress.py /path/to/FLACs new-output/degraded.csv > new-stress.txt
diff -r results new-output
diff results.txt new-summary.txt
diff stress.txt new-stress.txt
~~~

Omit the audio directory in replay.py to run only synthetic and mark
tests. The second generator in stress.py verifies each reference case
against an independent integer-delay construction. Its first check
caught a one-sample discrepancy before scoring. The B-to-A1 path is
490.47 samples rounded to 490. The difference of separately rounded
arrival times can differ from a rounded time difference. The generator
was corrected and the equality check now passes all 48 templates.

Next useful evidence would be stereo tags with independently localized
callers, identified direct paths and device logs spanning several new
encounters. Include actual nearby third animals and recorded pulse
repetition, then check unlabeled cases as well as successes.
