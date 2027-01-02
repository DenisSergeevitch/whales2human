# Does testing the pulse packet before pairing recover missed links?

Exploratory revision after [the first grid](summary.txt). The frozen
search lost all clean continuations and 40 of 48 clean on-grid
replicas before classification. Its degree-one test can reject the
first peak when several pulses in the opposite tag fit it. A known
centre test cannot show that the full detector works. Keep the
original five link decisions and conditional thresholds unchanged.

## Search before pairing

Use the original per-tag peak stage. At each accepted peak with at
least 516 samples before and 1080+996 after, measure P from the
leading template as before. Discard anchors with a hit at −P (±6,
same .65 criterion) to avoid using late pulses as independent starts.
Search the same local waveform curve over 1080 through min(12000,
last available lag with 996 samples of context). Save up to 16
largest correlations ≥.75, suppress ±30, earliest tie. For each
lag apply the frozen local rules. Only keep starts with evidence.
A unique restart takes precedence over a continuous prefix.
Multiple restarts abstain. Without a restart use the longest
continuous extension. This estimates the last visible pulse, which
can precede a hidden endpoint. Require the same state and P within
six samples across tags, both earlier and later time matches within
±20 ms of supplied alignment after ±8 waveform refinement, cross
scores ≥.70. Enforce degree one at both ends of this packet pairing.
Do not require independent amplitude detections of the later pulse.
Compare to the unchanged prior method, same intended timing tolerance
and all arms including failures. Score field counts on coarse offsets
and +1 s controls separately. Never replace a failed original link
with one discovered elsewhere.

## Extra challenge

For i=0..47 take each original internal and off_grid simulation and
add 48 to i in the generator. Vary the B restart delay by +41 samples,
keeping all three copied pulses together. Attenuate B by .7 including
its original noise. Add independent Gaussian noise SD .003 to both
tags from default_rng(20000+i) in A,B order. Verify swapped channels.
As a foil replace the second tag by the corresponding trial at
i+1, independent waveform and period. Also mask the middle two pulses
of a train as in the original missing case. Construct a second
interpretation of those observations by generating the finite prefix
and then a separately repeated last three pulses at gain .78^k with
the same polarity. Compare sample for sample, including the same noise.
No morphology rule should identify those causes from these samples.

Goal: at least 40/48 intended correct decisions on each of internal,
different_index, echo and off_grid with no opposite decisions there,
plus at least 40/48 on each new noise challenge, no restarts on
independent-tag foils. Report every shortfall, spurious link and
silent case. Even a pass is a construction result. The repeat and
masked cases already preclude an unconditional echo interpretation.
