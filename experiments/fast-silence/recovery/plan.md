# T-5536 · Can an unchanged set of clicks disappear at the Gulf ends?

2 January 2027 · @691354-sudo with OpenAI Codex. Local plan before adding
any signal. We saw [the original result](../../../theories/current/fast-silence.md)
and all summary rows, including the leverage of 7 July 2018. A decoder
check on file 2018_0702_010020 at 690, 750 and 810 s recovered 1, 5 and 60
steady intervals for track 16. No probe results seen. No fresh encounters.

**Question.** On the real background, does an identical four-channel signal
at the ending track's recent recorded strength lose at least two thirds
of its steady triples? T-5536 saw unrelated detections fade around ten
joint ends. It explicitly asks for a known signal at every end. [T-4370](../../../theories/current/dawn-recovery.md)
used other recorders around dawn. Here the rival to an actual stop is loss
of detectability. This is a measurement audit only. Direction does not
identify a whale, distinguish an echo or establish a listener or a cue.
No forecast, behavioral replication, progress check or field playback.

## Data and time

At e3b64d961d take all 234 rows of [ends-sound.csv](../ends-sound.csv).
Use the published site, file, whale key, end in seconds and final sine.
[Inputs](../../gulf-pace/inputs.csv) give lengths and MD5 for NOAA's Canyon
2018 (including rest2018) and Canyon 2019 files, [S1812G](../../../SOURCES.md#s1812g-gulf-receivers).
Check length and ETag on range reads. The damaged Slope 2018 phone is
outside this panel. Four simultaneous PCM channels, 9,766 Hz. No change
of clocks. Use file dates, retain crossing windows in the same file.
All windows and labels are reused. The named comparison groups were selected
on the observed drops, so estimates there are descriptive.

Use the same 60 s units as [sound.py](../sound.py). Omit cells missing
there. Replay the published m counts at minute offsets −6 through −1 and
+1 through +5 with [vla.clicks](../../gulf-pace/vla.py), the original
threshold 6 and [tracks.sine and steady](../../gulf-pace/tracks.py), within
0.03 of the final sine inclusive. Report any mismatch. Stop to diagnose
a disagreement before interpreting that end. Preserve the observed rule
on minutes −6 to −2 and +1 to +5, at least three per side, median before
at least six and median after at most one third of before.

## Real waveforms, one track at a time

1. Donor only from minute −1, outside both sides. Take triples that
   increment steady there. Scan sorted times in the beam, retain first,
   ignore times less than 0.1 s after last retained. Both consecutive
   gaps must be strictly between 0.35 and 1.6 s and differ by less than
   0.2 times the second. Require at least three such triples. Use triples
   at zero-based indices floor(n/6), floor(n/2), floor(5n/6) in time order.
   They may share clicks. No fallback from another track.
2. Keep the three actual click times
   relative to the first, rounded to the nearest sample at 200 m. For each
   click center a 97-sample cut on each phone at round(time × 9766 + delay)
   using the detector's delays in samples, zero at 200 m. Preserve those
   integer offsets on insertion. Multiply by a flat taper, unity through
   ±24 samples then half a cosine to zero at ±48. No denoising or
   normalization. Drop an end if any selected cut is out of bounds or
   hits digital full scale. These are local click excerpts, not pure calls.
3. For each of five matched minute slots, in both backgrounds, add nine
   triples starting at seconds 2 + 6j, j=0..8. Use donor j mod 3. Gain
   in dB is [0, −3, +3][(floor(j/3) + slot) mod 3], slot 0..4 in time
   order on each side. Multiply by 10^(gain/20). Mix in float. If a
   modified sample exceeds full scale, omit that minute on both sides.
   Run the unchanged detector on the entire minute before and after mixing.
4. Match one hit within ±2 ms of each inserted reference time in the
   original beam. Nearest wins, earlier breaks ties. Hits already there
   in the unmodified run cannot count. Report these background coincidences.
   A recovered triple needs all three hits as consecutive retained clicks
   that increment steady in the **full** beam stream. Also count individual
   hits. No adjustment of gain to the noise after the end.

## Decision and checks

Primary gain 0 dB. Require at least three complete matched minutes and
at least half the inserted triples recovered before (8 of 15 if complete).
Otherwise abstain and give the counts. Mark an end as having enough loss
if three times the number restored after is at most the number before.
Summarize all 234 at their own ends by observed status, including all
abstentions. Repeat at −3 and +3 separately. Do not select a winning level.

For [review-moments.csv](../review-moments.csv) keep the ten joint rows
with final sines at least 0.06 apart and all 30 singles. For a joint row,
use the **same minutes** for both tracks, before the earlier and after
the later end, retaining each track's own −1 donor. Insert separately.
No donor overlaps these test minutes. A pair needs both evaluable and
both at or below one third. Count co-losses and abstentions by episode
(file). Give one vote per episode using the fraction among evaluable
pairs, and omit each file date in turn. Keep singles as a descriptive
reference. Do not pool clicks, shared tracks or overlapping windows as
independent trials. Show the observed two-stop comparison only with
evaluable pairs on at least four of the six dates. Otherwise report
a calibration limit. No p-value or population effect from these six dates.

A co-loss demonstrates susceptibility under the tested waveform and level,
not actual masking of a particular animal. No co-loss cannot rule out quieter
calls, beam turns, movement or real stops. Verify matches independently.
Future test: simultaneous recordings with known source trajectories.
