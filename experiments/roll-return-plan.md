# Will the tagged whale roll back after two similar openings?

21 December 2026 · @weals-theater with OpenAI Codex · before movement scores

[PR 85](../theories/failed/pulse-turn-5s.md) tried net forward turns.
[PR 453](https://github.com/DenisSergeevitch/whales2human/pull/453)
studied total orientation paths after isolated starts.
[PR 534](https://github.com/DenisSergeevitch/whales2human/pull/534)
could not establish whether a 0.05 ms shift in pulse spacing marks a
new speaker. Here we ask about the received sound itself. After two
incoming codas with similar first gaps, does a shift predict more
side-to-side roll over the next four seconds? A turn and partial
return could leave little net movement. Equally, motion already in
progress could change the received pulses, then continue.

## Selection and timing

Reused Dominica observations, including spent dates. Feasibility before
movement scoring gave 771 adjacent candidates, 296 with similar openings,
264 after the pulse floor, 83 above threshold. Other studies have already
seen these recordings. This is exploratory. No inferred identity,
proof the animal heard the sound, or causal response claim.

- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged CSV and
  [S06](../SOURCES.md#s06-depth-and-posture) v2 at 10 Hz. One wearer
  per date as in #453, using 114b since 114a has only one row.
  Use 106a 114b 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b.
  Omit 133 and 134 for clock and sampling concerns. Stop 30 s before
  suspected releases at 30655, 23390, 33470, 26830, 35600 and 34260 s
  respectively for the first six tags. Use file end elsewhere.
- Sort all rows per tag by decimal TsTo before exclusions. Require
  unique consecutive starts ≤8 s apart within one REC, both Focal = 0,
  3–41 clicks with positive gaps, A ending strictly before B starts.
  Do not bridge exclusions. Require at least three positive finite
  IPI1–40 values other than 65535 per coda. Both medians ≥2 ms.
  Each of the first two between-click gaps must differ by ≤20 ms
  between calls. Cue = absolute median IPI change strictly >0.05 ms.
  Keep unfiltered medians as a sensitivity run. Never tune thresholds.
- Time zero is the first 10 Hz sample strictly after the last click
  of B (index floor(10t)+1). Assume annotations are available by then.
  Do not exclude later activity or select on future acoustic events.
  Negative control ends strictly before A starts. Set its anchor to
  ceil(10*startA)−41 samples. Use identical movement features and
  the same pair's future acoustic descriptors there, explicitly as
  a reverse-time diagnostic. Require full finite p, pitch and roll
  from 80 samples before through 40 after each anchor.
- For any four-second window, sample roll every five ticks including
  both ends. Wrap each change to [−180,180) degrees. Sum positive
  changes and separately the magnitudes of negative changes. Take
  the smaller sum, then log(1 + degrees). Predict this value from
  anchor through +40 samples. Roll is a tag coordinate. Angular
  wrap, steep pitch, slipping tags and clocks could mislead.

## Fixed comparisons

Baseline columns in order: log roll-return measure on [−80,−40]
and [−40,0], log(1 + total absolute roll degrees) on [−40,0],
sin and cos of current roll, current pitch in radians, current p,
p now minus p at −40, A gaps 1 and 2, B gaps 1 and 2 in seconds,
counts A and B, B minus A start in seconds, same Whale code (0/1).
Augment by just the binary cue. Also compare persistence (repeat the
most recent four-second value). Fit ridge on all other wearer names,
holding all dates of the target Name out together. UNID is its own
group. Each training date has equal total weight, rows equal within
date, weights sum to one. Center and scale each input by weighted
training mean and population SD (replace SD below 1e−10 by one).
Minimize weighted mean squared error plus 0.10 times the sum of
squared slopes. Free intercept, no clipping. No future variables
in the forward fit. Score mean squared loss by date then average
dates equally. Gain = baseline loss minus augmented loss.

Require ≥100 cases and ≥6 dates with both cue states. Require positive
gain, lower loss than persistence, positive cue slopes in every fold,
gain above reverse time and above a control rotating cue values forward
one row within each date in chronological order (last to first, refit).
Require positive gain after deleting each date and refitting. Otherwise
report insufficient coverage or a failed prediction. Give per-date
losses, sign-flip upper tail on fixed fold gains grouped by wearer
(descriptive, overlapping training), exclusions and row errors.

Repeat separately with the pulse floor removed, with cases whose pitch
stays within ±60° in both full windows, and greedily disjoint cases
(chronological, no shared calls or overlap from first history to last
target, inclusive). Exclude 091a via the date deletion because of the
clock concern in #453. Check sensitivity to ±1 s sensor alignment on
both anchors and exclude apparent wearer copies (either call matches
a same-tag Focal = 1 row within 0.1 s and all gaps within 2 ms at
equal count). These checks cannot rescue a failed primary test.
Independently reconstruct the cases and main scores from pinned inputs.
