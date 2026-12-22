# Checked against tag audio, how reliable are the caller labels and the published pulse intervals?

[T-748] · [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) · @egbred · 2026-12-21 · audit of reused recordings and tables · bounds corrected 2026-12-22 after review

Many listener and attribution tests here take two things from the
tables as given: which coda the tag wearer made (the focal or role-1
label) and the inter-pulse interval (IPI) of each coda, used as a voice.
This page checks both against the only public tag audio that can be
joined to those tables: four tags, three dates, two recording systems.
The detailed IPI adjudication is on a subordinate page,
[pulse intervals of other whales](audio-ipi.md).

**Caller labels: they behave as loudness labels, and agreement with them
cannot validate identity.** On all four tags the wearer label is almost
perfectly predicted by click level measured from the audio (AUC 0.94–0.99),
and on the 2018 tags by the annotators' own `Intensity` column (0.95–0.99).
Correct identity labels would show the same, because a wearer is the
loudest source on its own tag. So these checks do not show that the labels
are wrong; they show that agreement with them cannot separate the wearer
from a loud companion. This diagnostic was chosen after the score, and it
covers only sw061b, sw140a, sw140b and sw143a.

**A waveform tool adds nothing measurable over level.** Held out by date
and forced to decide every view, the tool scored balanced accuracy
**0.888, 0.849 and 0.873**, against **0.883, 0.861 and 0.864** for level
alone and 0.770, 0.684 and 0.716 for the table-IPI rule of
[T-71](voice-marker.md). With the same abstention band applied to level
alone (post hoc), level scored **0.919, 0.910 and 0.898** against the
tool's **0.952, 0.900 and 0.883**. The frozen verdict is **inconclusive**:
the tool abstained on 31.1 % of views on 2 March 2015, above the 30 %
limit. That abstention came from a join filter that dropped 12 true joins;
with them every frozen pass condition holds, but only post hoc.

**Published IPIs: right for the wearer's own codas, unreliable for other
whales' codas, and a single-receiver waveform reading does not fix that.**
Against a blind reading of the waveform, the table IPI is wrong in
**0 %** of wearer views and **22.5 %** of other-whale views on sw061b in the
DSWP table ([S19A](../../SOURCES.md#s19a-retagged-deployment), one tag,
census of the largest disagreements), and **9.1 %** and **36.7 %** in the 2018 worksheets
([S04](../../SOURCES.md#s04-may-recordings), sampled). A careful waveform
estimator is wrong on **16.9 %** and **29.9 %** of other-whale views. About a
quarter of the table's errors on other whales' codas are readings at half
the true interval (IPI/2). On sw061b 19 of the 20 wrong values are too
low, all at 2.72 ms or below, so the 22.5 % does not carry over to tags
whose other-whale values are higher. On the 2015 two-tag pairs
(sw090a/b, sw091a/b) only 21 of 583 such values are that low.

[Plans](../../experiments/caller-audio-plan.md) ([IPI](../../experiments/audio-ipi-plan.md)) ·
Scripts: [caller](../../experiments/caller_audio.py), [IPI](../../experiments/audio_ipi.py) ·
[Replay](../../experiments/README.md#caller-from-tag-audio)

## Which public audio can be joined to labels

| Source | Audio | Labelled rows joinable | Two whales tagged at once |
| --- | --- | --- | --- |
| [S04](../../SOURCES.md#s04-may-recordings) Gubnitsky et al. | 30 mono 60 kHz tag clips, 2018 | 604 worksheet rows with a focal flag (sw140a, sw140b, sw143a); 243 more unflagged | Yes, sw140a/b on 20 May 2018, two overlapping windows |
| [S07](../../SOURCES.md#s07-wham-clips) DSWP/WhAM, stereo 120 kHz | 219 clips (DTAG-3 format) | 218: clips 1204–1422 are S19A lines 2–219 (all sw061b, 2 March 2015) in recording, whale and line order; clip 1390 has no row | No (one tag in the table that day) |
| S07, other formats | 1,282 clips at 44.1–96 kHz | None to S19A: 228 length matches, all but 3 mono 44.1 kHz clips fail the click check. Clips 1–1203 appear to follow S01 `DominicaCodas.csv` rows in order (a lead, not used: that table has no IPI column, and its `IDN` may itself rest on IPI) | No |
| [S06](../../SOURCES.md#s06-depth-and-posture) vertical array | 30 five-channel WAVs, 13 April 2018, 5.15 GB | None (no tag or caller labels) | Array geometry |
| [S08](../../SOURCES.md#s08-hawaiian-array), [S09](../../SOURCES.md#s09-whalesonic), [S62R](../../SOURCES.md#s62r-remote-codas) | Towed, buoy, bottom and boat recordings | No per-caller labels | Array geometry (S08, S09) |

No public audio exists for the 2014–2016 two-tag pairs (sw090a/b,
sw091a/b, sw119a/b, sw078a/c) that most caller debates are about.

**The S07 join.** Each clip holds one coda with 0.5 s of margin, so clip
length minus one second equals the table's `Duration`. The frozen run
joined clips by length alone where the match was unique (189 of 219,
all sw061b) and then required a peak near at least 80 % of the predicted
click times, which 177 passed. After the score it turned out that the
whole stereo block follows the table: ordered by recording, `Whale` and
line, all **218** clip lengths match `Duration` within two samples, with
one clip (1390) left over. All 189 length-unique joins agree with that
order, so the 12 click-check failures are true joins. A review
inspection found them to be high-SNR non-wearer codas in which one or
two located peaks jumped 1–1.9 ms to another pulse of the same click.
`audio_ipi.py --s07-map sequence` and `caller_audio.py --s07-join
sequence` rebuild and length-check this map.
The +30 ms control that passed 24 of 189 is not a null: shifting marks
later lands them on the wearer's own pulse train and its reverberation,
so all 24 passes are wearer codas; shifting them earlier passes
0 of 189. [#83](https://github.com/DenisSergeevitch/whales2human/pull/83)
found that many S07 clips share exact audio with other clips. Exact
copies can only link clips of the same format, and every stereo 120 kHz
clip is from 2 March, so the date split is not breached; but the
2 March views are not independent units.

## The caller labels

### Frozen test: a waveform tool against the table-IPI rule

The [plan](../../experiments/caller-audio-plan.md) (commit `2a48c232`)
was frozen before any audio feature was computed. Clicks were located as
the largest 2–24 kHz envelope peak within ±2 ms of each annotated time
(all 6,029 marked clicks fell inside their files). Per click: peak level,
an envelope-autocorrelation IPI (1.5–5.5 ms), spectral centroid and, on
stereo clips, the lag between the two hydrophones. The wearer reference
for each tag is label-free: the codas at or above the tag's 75th level
percentile. A ridge logistic rule on level, IPI distance and centroid
relative to that reference was fitted on two dates and scored on the
third, abstaining when 0.2 < P < 0.8. The scorer was drafted before the
plan commit and first run on audio after it; it was committed only with
the first result, so the order of plan and score rests on the commit
times and the agent's record.

| Held-out date (views, wearer) | Tool, forced | Level only (B3) | Table IPI (B1) | Audio IPI only (B2) | Tool, abstaining (frozen) |
| --- | --- | --- | --- | --- | --- |
| 2 Mar 2015, sw061b (177, 90) | **0.888** | **0.883** | 0.770 | 0.790 | 0.952, 31.1 % abstain, ECE 0.122 |
| 20 May 2018, sw140a/b (432, 212) | **0.849** | **0.861** | 0.684 | 0.615 | 0.900, 16.4 %, ECE 0.076 |
| 23 May 2018, sw143a (172, 117) | **0.873** | **0.864** | 0.716 | 0.626 | 0.883, 6.4 %, ECE 0.075 |

Balanced accuracy. The majority rule scores 0.500 everywhere. B1 takes
its signature from the labelled wearer codas, so it is optimistic.
**Frozen verdict: inconclusive.** The tool beat the majority rule on all
dates and B1 on all three, kept ECE ≤ 0.10 on two, and abstained ≤ 30 %
on two of three. The fitted weights put almost all the load on level
(standardized weight 3.3–3.7), little on IPI distance (−0.3 to −1.2) and
almost none on centroid (|w| ≤ 0.17).

**Correction after review.** The frozen score used a peak helper that
subtracted twice the parabolic correction from the autocorrelation peak
height (the peak position was right). That height decides whether a
click gets an IPI (≥ 0.2). Fixed in `64229fbd`. No click changes side
of the cutoff: 0 of 4,939 S04 clicks and 0 of 1,321 S07 clicks (all
218 joined views); where the gate applies, the corrected heights are
at most 0.005 lower. Every number on this page and the frozen verdict
(inconclusive) are unchanged; the replay output is byte-identical before
and after the fix.

### Checks added after the score

None of these can change the frozen verdict.

- **Equal abstention (review).** Level alone with the same 0.2–0.8 band
  scores 0.919, 0.910 and 0.898 (abstaining 31.1, 18.8 and 7.6 %). Made to
  abstain on exactly as many views as the tool, it scores 0.919, 0.910
  and 0.902. Level matches or beats the tool on two of three dates; the
  tool's gain over B1 is a gain of loudness.
- **The join (review).** Scored on the full joins, 2 March 2015 gives
  0.961 with 25.4 % abstention and ECE 0.087 (189 views, length-unique
  joins without the click check) and 0.955, 26.1 % and 0.088 (all 218
  views, sequence join). The 2018 dates stay at 0.900–0.905 and
  0.883–0.885. On both joins every frozen pass condition holds. This is a
  post hoc result; the frozen verdict stays inconclusive.
- **Units (review).** Within each held-out date, accuracy on decided views
  varies by file: 0.83–1.00 across the eight recording chunks of
  2 March (one deployment), 0.75–1.00 across the 13 files of 20 May and
  0.76–1.00 across the 9 files of 23 May. Codas linked across sw140a and
  sw140b enter twice. The Wilson intervals (accuracy 0.967, 0.903, 0.932)
  treat views as independent and are therefore too narrow.
- **Loudness.** Focal-versus-other AUC for audio level is 0.978, 0.991,
  0.940 and 0.959 (sw061b, sw140a, sw140b, sw143a). On S04 the
  worksheet `Intensity` alone gives 0.990, 0.946 and 0.972, and audio
  level tracks it (Spearman 0.95, 0.98, 0.88).
- **Clipping.** Wearer clicks are saturated on two of three 2018 tags: at
  least two samples at ≥ 0.999 of full scale within 0.5 ms of the peak in
  **33.3 %** of wearer clicks on sw140a, 8.1 % on sw140b and **35.0 %** on
  sw143a (54 % and 63 % of wearer views on sw140a and sw143a), against
  ≤ 0.3 % of other-whale clicks and none on sw061b. On those tags "level"
  partly means "clipped". Merged [#389](https://github.com/DenisSergeevitch/whales2human/pull/389)
  documents clipping in the same S04 windows.
- **Two tags on 20 May 2018.** Rhythm matching links the same 22 codas
  across sw140a and sw140b as [T-202](../failed/sensor-shape.md). In all
  11 single-credit links the louder tag is the credited wearer's. A click
  should reach its own wearer's tag first: in window a15/b19 the
  louder-tag and earlier-arrival orders agree in 9 of 9 links, but in
  window a16/b21 in only 6 of 13, no better than chance. Level and timing
  disagree there, and that window stays unresolved.
- **Stereo lag: an uninformative test, not a negative result.** The fixed
  rule (lag within 3 MAD of the loud reference) gave balanced accuracy
  0.615 on sw061b; as a single cue, 1 − AUC is 0.675. But the rule's
  threshold (13.85 µs) is wider than the interquartile range of both
  groups, so it called almost everything wearer (88 of 90 wearer codas
  and 65 of 87 others). The search spanned ±200 µs, while a review
  measurement of broadband lags suggests the two hydrophones of one tag
  allow only about ±17–20 µs (inferred from the data; no published
  spacing was found). A centimetre-scale two-element baseline gives one
  cone angle at best, so this rule could not have separated callers.
- **Spectral centroid** flips direction between tags (AUC 0.30, 0.77,
  0.44, 0.57) and is not a stable cue.

## The published pulse intervals

The first, exploratory audit compared the prototype's audio IPI with the
tables: within 0.10 ms for 91.9 % of 86 S19A wearer codas and 64.8 % of
71 other-whale codas (S04: 84.0 % and 53.1 %). Those are disagreement
rates between two methods, not error rates. Reviewers found
physiologically implausible values (below 1.75 ms or above 4.5 ms) on both
sides, and the prototype had known flaws: no baseline removal, a
1.5–5.5 ms search that contains IPI/2 for IPI ≥ 3 ms, a 16 ms window that
can take in another whale's click, and a self-test of identical noise-free
pulses (maximum error 0.031 ms, not "within 0.03 ms" as first written).

A second, frozen estimator and a blind adjudication replace that
comparison ([details](audio-ipi.md); plan `3f73cff7`, estimator frozen in
`5e715e2d`). It adds a guard against IPI/2 and IPI/3, a −6 to +14 ms
window anchored on the largest peak near the cue, per-click refinement, a
cepstrum cross-check and a confidence flag, and its self-test includes
echoes, extra pulses, clipping, 6–40 dB SNR and sub-sample IPIs (686
clean confident codas, median error 0.0034 ms). It still has no explicit
baseline removal, IPI/2 remains its main error, and a strong overlapping
source can still enter the window. Disagreements were drawn by stratum,
plotted without values and read by eye; the readings' hash was committed
before the key was opened. After the first sample was scored
(non-wearer table error 31.6 %), a census was planned (plan addendum)
and read every remaining S19A non-wearer view that differed by more
than 0.25 ms. Either value gives the same frozen decision.

| Codas | Table wrong | Waveform estimator wrong |
| --- | ---: | ---: |
| S19A wearer, sw061b | 0.0 % (0–0.9) | 1.2 % |
| S19A other whale, sw061b (census) | **22.5 %** (17.0–29.5) | **16.9 %** (11.4–25.2) |
| S04 wearer | 9.1 % (3.8–14.7) | 4.1 % |
| S04 other whale (6 per stratum) | **36.7 %** (16.1–47.6) | **29.9 %** (14.0–42.7) |

Stratum-weighted, with stratum Wilson bounds. Among the 29 largest S19A
disagreements, the table was wrong alone in 11, the estimator alone in 6,
both in 9, and 3 were ambiguous. Of the table's errors on other whales'
codas about a quarter are IPI/2 and most of the rest read 0.64–0.85 of the
true spacing. This is the measured error profile on sw061b: 19 of the 20
wrong values are too low, at table values of 1.13–2.72 ms (the halves at
1.19–1.69 ms), and one is too high, at 4.33 ms. Halves are 5.6 % of all
sw061b non-wearer views. The estimator's errors are IPI/2 or a strong early arrival
taken as the first reflection. **Both methods are unreliable for
other whales' codas from a single receiver.** Wearer IPIs are reliable in
S19A; in S04 they carry small offsets.

## What this means for other tracks

**Corrected after review (2026-12-22).** The first version of these
checks used a uniform error model: 22.5 % of all non-wearer values wrong
at random, half of them doubled. The checks now use the measured
profile. The error probability depends on the table value, errors are
almost all too low, and a quarter are halves
([model and bounds](audio-ipi.md#what-depends-on-non-wearer-table-ipis)).
Each check re-ran the published script unchanged on non-wearer IPIs
perturbed with that profile. The conclusions below replace the earlier
ones. The uniform runs are kept only as an unrealistic worst case.

- **Role 1 means "loudest on this tag".** That is usually the wearer, but
  a close companion can take its place and nothing in the labels can show
  when. Agreement with the labels, including this tool's, is not a check
  of identity.
- **Non-wearer table IPIs are not a voice on their own.** On sw061b about
  one in five is wrong. Almost all of those are too low, at 2.72 ms or
  below, and halves are 5.6 % of the views. A non-wearer value well below
  the day's plausible IPIs is suspect. Keep a value only where two
  receivers agree, or where it is the wearer's own view.
- **[Pair voice](pair-voice.md) ([#747](https://github.com/DenisSergeevitch/whales2human/pull/747)).**
  On these tags only 21 of 583 non-wearer values are low enough for the
  measured too-low errors. The model expects 3.7 % of the values to be
  wrong there, not 22.5 %. On 1 April 2015 two voices hold in all 200
  draws. On 31 March they hold in 150 of 200, so that verdict is still
  sensitive by this audit's frozen 10 % rule. Every changed draw contains
  a simulated too-high error: the census's single error of that kind,
  applied at 2.4 % to far views above 2.72 ms. On 60 of those 68 links the
  far view agrees with the wearer's own view within 0.10 ms. Using only
  each wearer's own view, which needs no other-whale value, keeps two
  voices: 41/55 and 13/13 on 31 March (one view exactly at the 3.400 ms
  midpoint) and 24/24 and 24/24 on 1 April. A review of the wearer's own
  views of the questioned PINCHY credits found only rows 2100 and 2152
  clearly outside her spread, the two rows the caller check of
  [Five clicks and a long dive](../../discoveries/dive.md) already names.
  No public audio covers them.
- **[Alternating voices](alternating-voices.md) (T-176).** A-B-A-B stays
  ahead: median 14 of 75, with an alternative pairing in 22 of 500 draws
  and never in more than one window. Table errors explain only part of
  its "36 disagreed within a role". If every role were consistent, about
  17 of the 75 windows would contain a wrong value, 11 of them among the
  36. The earlier reading, that the 36 are close to what table errors
  alone would give, rested on the uniform model and is withdrawn.
- **[Size and reply](../failed/size-reply.md) (T-403).** The pooled
  difference stays negative in 182 of 200 draws (median −0.063, −0.170
  to +0.021), so the failed verdict holds, just inside the 10 % bar. The
  larger-caller group grows from 41 to a median of 71 codas, and 31 of
  those were not larger in the published labels. Nearly all of these
  changes fall on 2 March 2015 (sw061b), where 120 of the 179 development
  cases have a non-wearer value at or below 2.72 ms. The size classes on
  that date therefore carry many table errors. The earlier statement
  that table errors dominate group membership rested on the uniform model
  and is withdrawn.
- **[Two tags disagree on the pulses](../../discoveries/pulse-views.md).**
  The sw119b value of the highlighted coda is 0.533–0.556 of the sw119a value
  click by click (0.544 for the coda), the shape of an IPI/2 table reading. No audio
  exists for that pair to confirm it.
- **Work that cites this audit.** [Pair voice](pair-voice.md) reports the
  earlier uniform bound. [T-787](../failed/focal-band.md),
  [T-914](stereo-caller-label.md) and [T-877](depth-credit.md) look for
  caller labels that do not rest on loudness or on one date. The 22 % that
  [T-1081](listener-rule.md) and [T-1083](other-shortage.md) quote is
  the sw061b rate. On other tags the share of wrong values follows how
  many non-wearer values are low. [T-752](clip-provenance.md),
  [T-1000](../failed/join-pulse.md) and [obs403](../failed/obs403.md)
  reuse the S07 sequence join.
- Related work: [#404](https://github.com/DenisSergeevitch/whales2human/pull/404)
  saw loud non-wearers in the same 2018 audio, and
  [#182](https://github.com/DenisSergeevitch/whales2human/pull/182)
  found a caller classifier that failed across dates.

## What this cannot show

All of this reuses recordings that other studies have analysed. Four
tags on three dates from two recording systems are a thin basis for
transfer; the IPI error rates were measured on sw061b (2015) and on three
2018 tags and are applied elsewhere only as a sensitivity bound. The
truth for an IPI is what one reader saw in the waveform, from plots that
showed the estimator's peaks; a surface echo that copies the whole pulse
train would fool both. The S04 non-wearer rate rests on 6 cases per
stratum. Nothing here names the other whale, and nothing says who heard a
call. Per-view values stay outside the repository because S04 and S19A
carry no dataset licence. Our own blind readings of the S07 plots are
committed in [audio-ipi-readings/](../../experiments/audio-ipi-readings/)
(case number, reading and a note on pulse times), so the 22.5 % can be
reproduced. The S04 readings are not published.

"Wearer" here always means the table's focal flag; no claim names an
animal. Support for attachment over the intervals used: the 218 S07
codas lie within the first two hours of one sw061b recording on 2 March
2015. Their focal clicks are the loudest on the tag, and their table
IPIs stay within 3.07–3.15 ms (5–95 %), as one wearer would give. On
the 2018 tags focal clicks are the loudest (AUC 0.94–0.99) and often
clipped, but sw140b's focal IPIs spread over 2.41–3.48 ms, so some of
its focal views may be another whale. No period of doubtful attachment
was identified, and none was tested beyond this. The wearer error rates
(0 % on sw061b, 9.1 % on S04) include every focal view.

## Next test

A label that does not come from loudness: arrival order on synchronized
tags with clock drift modelled, or source positions on an array. Then
read non-wearer IPIs from two receivers' audio of the same coda and keep
only values on which both agree. That measurement needs raw audio from
the 2015 multi-tag days, which is not public.
