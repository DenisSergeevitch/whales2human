# Does a delayed waveform continue a pulse train or restart it?

T02 · @maximlafe with Codex · exploratory method. The paired S04
[discussion](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038061055)
found a possible 3.25 ms index mismatch at short delays. Here test
five **long** links (18–200 ms) previously counted on the same
20 May 2018 files. We do not subtract pulses or estimate a caller
change. [#3412](https://github.com/DenisSergeevitch/whales2human/pull/3412)
compared pulse spacing across paths. [#3828](https://github.com/DenisSergeevitch/whales2human/pull/3828)
and [#3892](https://github.com/DenisSergeevitch/whales2human/pull/3892)
motivate explicit ambiguous controls. A second emission of the same
packet can mimic a replica. A periodic external path can mimic an
internal train. Neither morphology identifies a source or a surface.

## Input and previous gate

No manual marks for the file search. Verify the four S04 hashes.
A15/B19 and A16/B21 use A minus B of −1190 and +18277 ms following
[#5562](https://github.com/DenisSergeevitch/whales2human/pull/5562).
Keep the same +1 s controls. No clock error bounds inferred. Rebuild
the previous local tag-distance links exactly. Mono 60 kHz PCM, first
difference with first value zero. Aligned 1 s cores, 120-sample bins.
Earliest maximum absolute difference in each bin must be nonzero,
earliest maximum within ±180, complete and unclipped (raw magnitude
<.999) within ±38, peak within ±30 at least 12 times median absolute
difference of core. Refine within ±6, require complete unclipped ±45.
Centered absolute Pearson of 61 samples, denominator >1e-14,
earliest maximum within ±8. Pair A to B with score ≥.70 and
corrected lag within ±1200 of offset, allowing extra 8 before
refinement. Keep degree one at both ends. Use aligned B. Require
±38 samples around each endpoint. Match events with both local
gaps 1080–12000 samples before and after independent ±8 refinement
and scores ≥.75 on both tags. Keep only links whose earlier and
later events both have degree one in this graph. Number in time
order within A clip. Expect 4 and 1 links, with 1 and 0 in controls.
Report all outcomes, no absolute field times. Compare every selected
index and delay to the frozen earlier implementation before reporting.

## Independent local measurement

For each tag measure only within-channel gaps. Input is a pair of
candidate centres t and t+D in the difference signal. Require complete
raw support t−30 through t+D+996 (two periods plus six samples and
template half width), finite and unclipped at the two ±30 templates.
Any scored window with clipping scores zero. Score earlier template
against each 61-sample window of the signal with centered absolute
Pearson. For each integer P=120..480 (2–8 ms), take the smaller of
the scores at P and 2P. Require ≥.65. Choose the smallest P reaching
95% of the maximum and ≥.65. Refine the reported P to the best score
within ±6 of that choice in the search band, earliest tie. Without a
period withhold. Let hit(L) mean maximum at L±6 ≥.65. A supported
primary pair must also have correlation ≥.75 at D. Require median-free
waveform evidence only. No level threshold on the tail.

For continuation require D within 6 samples of kP, k=round(D/P)
(ties even), 3≤k≤12, and hits at every intermediate multiple
P through (k−1)P. For restart require D≥5P, hits at D+P and D+2P,
and no hits at D−P and D−2P. A late restart repeats the earlier
shape after a gap. Both tags must agree on the morphology and
period within 6 samples. Internal indices may differ. If either
tag fails or evidence competes, withhold. Never force a binary
label. Compare accepting all initial links and rejecting a link
only when D is within 6 of an integer multiple on both tags (same
3..12 range and period agreement). A missing period permits the
latter baseline to pass. Audit the three published short-pulse
examples on A16 separately, refining within ±120 of the published
centres on A. Report period availability, no claim of independence.

## Fixed controls

A trial is one two-tag link. Distinguish the conditional screen at
known centres from an end-to-end run. For each of 48 seeds 10620+i,
P cycles through 162,195,247,314,391,455 samples. Set k=max(6,
ceil(1080/P)+1). At 60 kHz use 0.4 s, direct centres A=6000 and
B=6060 with clock offset 0. Draw one 61-sample standard-normal
pulse times Hann scaled to peak .35 then independent noise SD .0015
(A then B). Earlier peaks at 0,P,2P have gains .78^j. Use the same
shape in both tags. Scores computed on first differences, no AGC.
Use these placements on each tag:

* internal: continue the decreasing sequence to kP. Also use a case
  where B continues to (k+1)P as its target, A unchanged.
* echo: place inverted copies of all three at kP, gain .30. Compare
  an off-grid echo at kP+round(.38P) on both, weak copies at .03
  on-grid and on-grid copies in noise SD .015.
* missing: continue through k+2, suppress k−1 and k−2. This adversarial
  dropout is still generated by one regularly spaced sequence.
* repeat: an independent second emission identical to the on-grid echo,
  including polarity. Verify sample equality before drawing conclusions.
* different: add only a new independent pulse at kP, gain .30, same
  generation rule, drawn after noise. Also test a lone matched pulse
  at kP without any tail. Empty morphology must withhold.

At supplied centres score the same refinement of D within ±8 as the
file search. Compare continuation and replica decisions and abstentions
on all trials. For end-to-end count the intended earlier peak within
±30 samples on both tags and both delays within ±8. Record misses
before classification and any unrelated flags. Never score a missing
link as correct rejection. Main success requires fewer accepted
internal links than accept-all on the two clean continuation arms
and more recovered echoes than the integer veto on clean on-grid
echoes, ≥40/48 correct morphology in each of those three arms,
no opposite labels there. Report false echo decisions on missing
and repeat separately. Any accepted sample-identical repeat rules
out causal identification. Failure of the upstream detector to
recover ≥40/48 in any clean arm fails autonomous use even if the
conditional comparison passes.

Repeat internal, echo and off-grid arms on 24 original background
pairs per recording pair. For i=0..23 take 0.4 s starting at 25+3i
seconds on A, corresponding B by prior offset. Use the same generated
waves plus background without rescaling and the same nominal centres.
These are artificial placements on one reused day. Count clipping,
misses, abstentions, opposite and extra decisions. No rate estimate
on natural audio. Audit offset controls and do not infer caller,
listener, clock steps, independent encounters or behavioral outcomes.
