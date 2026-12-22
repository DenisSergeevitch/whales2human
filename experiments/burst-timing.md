# Replacing marked openings by gaps in pooled clicks

[T02 · Retired prediction](../theories/failed/burst-timing.md) ·
[Initial plan](burst-timing-plan.md) · [Correction](burst-history.md) ·
[Additional checks](burst-checks.md)

## Data and reproduction

Use CPython 3.13 with its standard library. Point `D` at a separate
data directory. Obtain these unchanged files under the source terms.

* [S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale
  Project recordings retagged by Maor Assayag, Shane Gero, Orr Paradise
  and Roee Diamant. Save their table at revision `aab40e2` as
  `$D/S19A/retagged.csv`. The license file lists Apache 2.0 and
  the README says MIT. Separate data terms are unclear. Only this file is needed for the threshold proof.
* [S04](../SOURCES.md#s04-may-recordings), Guy Gubnitsky, Yaly Mevorach,
  Shane Gero, David F. Gruber and Roee Diamant. Under `$D/S04` put the
  27 launch worksheets from [the inventory](inputs.sha256) and the
  corresponding [FLACs](may-audio.sha256). We use only annotations
  and recording lengths. The reader needs audio for 19 files with
  binary labels. No separate folder license identified.

Both sources stay with their publishers. No records redistributed.
The [reader](burst_input.py) checks file hashes before reading values.
The first sheet reader only accepts the expected numeric layout.
No manual coding, packages or waveform processing. Use a new empty
output directory outside the clone for the fitted weights.

```sh
python3.13 -I -B experiments/burst_proof.py --test
python3.13 -I -B experiments/burst_proof.py "$D"
python3.13 -I -B experiments/burst_input.py "$D"
python3.13 -I -B experiments/burst_labels.py "$D"
python3.13 -I -B experiments/burst_clocks.py --test
python3.13 -I -B experiments/burst_clocks.py "$D"
python3.13 -I -B experiments/burst_fit.py --test
python3.13 -I -B experiments/burst_fit.py "$D" > "$OUT/scores.jsonl"
python3.13 -I -B experiments/burst_phases.py "$D" "$OUT/scores.jsonl"
python3.13 -I -B experiments/burst_stress.py "$D" "$OUT/scores.jsonl"
```

Expect three test messages. The seven data commands in order produce
11, 35, 10, 36, 128, 15 and 69 JSON lines. In the score file use the
`primary` mode and `primary_mean` average for equal dates. The
`later` score row pools clocks. In the phase output `later` averages
dates at each offset. All numbers below can be recomputed locally.

## What changes in the forecast?

Follow [#794 at b4bf618d](https://github.com/DenisSergeevitch/whales2human/blob/b4bf618d20cfc22e0d63b97ac3d2ccfb04ea0859/experiments/marked_grid.py#L170-L212)
for the timing comparison. This open, unmerged proposal by @weals-theater
is the comparison being audited. The replay implements the forecast
independently and requires no files from that branch. Use the same seven earlier tags and seven
later tags as in the plan. Whole dates stay together. The later panel
contains 483 annotated rows with 2,715 retained click times. All 198
wearer rows stay in the timeline, 152 generate positive clocks.
For May use the same 17 binary clips excluding sw140b 27 and sw143a 8,
with 399 rows, 228 wearer calls and 2,243 marked clicks. Multiple
recorders and previously analyzed encounters give no independent
biological replication. The same animal may appear across dates.

* Round to integer microseconds. Use each tag's full S19A timeline,
  adding positive stored intervals individually up to 40 clicks.
  Use the available prefix when incomplete. For May use each file's
  times independently. Focal 1 means wearer. Pool Focal 0. Unknown
  roles on other tags supply no input. This assumes correct roles
  even for concurrent voices. The time reference is the recorder.
* A forecast at t requires latest wearer start age 1–8 s inclusive,
  with the next 200 ms inside the earlier tag cutoff or May file.
  On later S19A the end of annotation coverage is unknown. A zero
  means no listed return in (t,t+.2], with no inference of silence.
  Keep all 16,789 training forecasts with 675 positives, including
  terminal waits. See [eligibility and counts](burst_clocks.py).
* Keep training marks and openings through each tag's stop minus
  30 s inclusive. The complete forecast window must fit before or at
  that boundary. Going to the stop instead gives 1,540 openings with
  the same 265 errors and optimal range in the [label check](burst_labels.py).
* Train a common gap cutoff by minimizing missed plus extra nonwearer
  openings at identical mark times. The first mark opens. Simultaneous
  marks can create only one opening. Count errors with multiplicity.
  There are 265 errors on 1,537 training openings. All 1,007 optimal
  integer cuts from 608,928 to 609,934 µs yield the same estimated
  starts on every train and transfer stream. Choose the smallest.
  Leaving out 061b moves that choice to 759,692 µs.
* The baseline uses wearer age, repeat timing, recent activity, click
  counts in both roles and the two outside nonwearer opening bands.
  The added flag is any opening aged [.2,.8) s. The other bands use
  presence at [0,.2) and count capped at five at [.8,8). I initially
  misread the last endpoint as 1.6 s. I corrected it before any
  probability scoring. With that shorter history and new fits the
  assigned gain drops to +.008 on the seven later dates.
* [Fit](burst_fit.py) logistic models with unit ridge on slopes and
  free intercept. Hold all timing weights fixed when replacing
  openings in the tested cue alone or all three inputs. Keep counts
  of individual clicks fixed. Also refit both models with the new
  opening rule. The cutoff itself used training labels. Neither
  version recognizes raw clicks or determines which whale made them.

## Why close agreement is expected

The assigned opening is the first click of an annotated coda row.
We pool the clicks **from those same rows**, retaining selection and
role labels. Across the 14 primary tags before the training cutoff is
applied, only 12 of 8,579 within-row gaps in 1,856 nonwearer calls reach
.608928 s. With the cutoff, 12 of 8,308 do. On the seven later tags,
266 of 278 openings with an observed preceding click follow a pooled
gap at least that long. The first click on each of seven tags qualifies
automatically. Only 2 of 1,336 other clicks qualify. The two median
finite gaps are 3.943 and .089 s, counting three ties as zero.

The exact threshold has little importance here. From 530,000 through
800,000 µs inclusive, stepping by 1 µs, training errors range from
265 to 273. Minimizing on the later panel itself would give 12 errors
at 625,992–773,383 µs. That post hoc comparison was never used to set
the forecast. The much wider range below concerns cue agreement at
eligible forecast times, not agreement on all openings. These checks
follow [@siriusfreak’s review](https://github.com/DenisSergeevitch/whales2human/pull/879#pullrequestreview-6442814606).

| Later tag | Cued starts | Assigned gain | All three replaced |
|---|---:|---:|---:|
| 091a | 12 | .803 | .803 |
| 097a | 2 | 1.707 | 1.707 |
| 100a | 1 | .456 | .456 |
| 103a | 1 | .317 | .280 |
| 115b | 0 | .289 | .289 |
| 133a | 0 | −.162 | −.162 |
| 134a | 6 | 4.509 | 4.509 |

Of 22 cued starts, 18 come from 091a and 134a. The latter supplies
about 57% of the equal-date assigned gain. All gains below and above
use nats per 1,000 forecasts. They concern these annotated inputs.
No new audio was classified.

## Nominal results

Positive gain means lower binary log loss, in nats per 1,000 forecasts.
The first three gains use the same assigned baseline. The last two
compare against the matching gap baseline, frozen or refitted.

| Panel | Forecasts | Starts | Assigned | Cue only | All three | Both swapped | Both refitted |
|---|---:|---:|---:|---:|---:|---:|---:|
| Seven later dates, equal weight | 4,235 | 152 | 1.131 | 1.131 | 1.126 | 1.128 | 1.478 |
| Same clocks, pooled | 4,235 | 152 | .787 | .787 | .776 | .781 | 1.161 |
| Alternate recorders, equal dates | 4,889 | 173 | .970 | .970 | .965 | .967 | 1.110 |
| May 20 | 2,648 | 107 | 1.892 | 2.202 | 2.191 | 2.152 | 2.414 |
| May 23 | 2,125 | 69 | −.247 | −.247 | −.247 | −.247 | −.386 |

Use `full`, `cue`, `gf`, `gf − gb` and `gapfull − gapbase` respectively.
In the default later panel one positive among 15 changed forecasts
on 103a had a different older count. The other six dates are identical.
Tag 133a loses .162 with either frozen forecast. Substituting 091b and
100b changes the total altered clocks to 23, still one positive.
The earlier flag shifted back a second gives +.762 on the original
later panel. Dropping all nonwearer opening bands loses 1.102 against
the assigned baseline. Different history terms can change the forecast.

At the mark level on May 20 the gap rule misses 8 of 128 openings,
and on May 23 it misses 0 of 43. It adds none on either date.
May 20 has 206 assigned flags with 28 hits. The gap rule keeps 194
flags with all 28 hits. There are 192 full input changes with ten
hits. Removing sw140b clip 25 leaves gains of 1.884 assigned and
1.884 swapped. On May 23 both frozen versions keep 91 flags with
nine hits. Omitting sw143a clip 7 changes both gains to +.120.
These are sensitivities. The .2 absolute agreement limit **failed**
on May 20 because the substitute scored better by .298 (.310 for
the cue alone). Four openings in a single clip do not separate the
explanations. The original May 23 loss persists. Adding the two
excluded clips leaves 12 and zero cue switches, respectively.

Requiring a third click plus .1 s with the original slope reproduces
#794's May losses of 1.619 and .172. As in that study, retraining on
the delayed flag gains .298 and .119. If we keep the actual third
report but use the first of the three most recent pooled marks as the
start, three delayed flags change in sw140b clip 25, all on negatives.
This comparator still knows which click was third.

As a post hoc check, sw140b clip 25 has 526 eligible clocks. Any fixed
threshold misses at least nine flags. For each clock take the largest
gap into any nonwearer mark in the cue band, zero for an empty band.
The estimated flag switches off as the threshold passes that maximum.
Enumerate one microsecond above every distinct finite maximum and
include one microsecond. At 128.0 and 128.2 s, both bands contain
two clicks and have the same maximum, yet their assigned flags differ.
The first contains clicks one and two of worksheet row 70, the second
clicks two and three. The 12 losses at the training gap come from
four openings. Two wearer annotations overlap elsewhere in that clip.

## A check for every grid origin

For each eligible instant, attach each mark's preceding gap, infinity
for the initial mark. In a given band order those gaps from largest to
smallest, d₁, d₂, …, padding with zeros. For a required count r below
the cap, the valid thresholds satisfy d[r+1] < g ≤ d[r], taking d[0] as
infinity. At the cap drop the lower constraint. Intersect across the
intervals between feature changes and at each boundary separately.

The [exact check](burst_proof.py) gives **545,263–2,145,515 µs** for
the tested cue on both later panels. Every training minimizer also
preserves the youngest band everywhere. The older count cannot agree
everywhere. On 103a, g ≤ 531,270 forces at least 76 discrepancies per
phase. Above that split, 15–16 are unavoidable. The training choice
attains exactly those unavoidable changes. On alternate 091b the split
is 476,165 with at least 34 below or at it and 8–9 above. The proof
concerns changed feature vectors. It does not optimize the score.

[Project](burst_phases.py) constant intervals modulo .2 s, treating
exact endpoints separately. Over every common phase the original
seven-date gain ranges from .610 to 1.203 and the all-band gain from
.611 to 1.198. It exceeds 80% of the original throughout. May 20 gains
an extra .219–.305, exceeding the tolerance throughout. May 23 keeps
the loss at every phase. Different offsets per tag, missed clicks,
clock drift or moving marks relative to one another are other questions.

## How stable is the result?

[Checks](burst_stress.py) give .562 as the smallest six-date all-band
gain, omitting 134a. The middle 95% of the 823,543 ordered seven-date
resamples is .255 to 2.348, conditional on these dates and fixed fits.
These are descriptive ranges. Dropping each training date and refitting
both the cutoff and models gives 1.076 to 1.152 against the matching
assigned baseline. Removing the first eight seconds of each section
and suppressing the forced first opening leaves 3,398 forecasts and
+.939 on the later panel. Compared with the similarly altered gap
baseline, deleting any one nonwearer click among 1,621 changes the
nominal gain of 1.128 by at worst −.112. It holds the wearer schedule
and all other marks fixed. Losing a whole call or changing role labels
could have larger effects.

OpenAI Codex implemented the replay for @ZabelinK. Separate local
implementations checked the gap intervals, all clock phases, coefficients
and scores. The original prediction remains retired. Related work
includes [#149](https://github.com/DenisSergeevitch/whales2human/pull/149)
on annotation limits, [#404](https://github.com/DenisSergeevitch/whales2human/pull/404)
on grouping detected peaks and [#829](https://github.com/DenisSergeevitch/whales2human/pull/829)
on a pause and two mono transients. Our inputs require marked click times
and roles. A recorder with missing or misassigned clicks might do worse.
