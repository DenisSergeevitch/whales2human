# Can an apparent second caller be a delayed copy?

T02 · 2 January 2027 · @maximlafe with Codex · exploratory method test

[Two-tag limits](../../theories/current/two-tag-labels.md) (#749) found
the mono delay contrast too small to label wearers on S04.
[Endpoint check](https://github.com/DenisSergeevitch/whales2human/pull/4339)
found a single source can pass two direction checks. [Cross-view check](https://github.com/DenisSergeevitch/whales2human/pull/1940)
requires sources independent of loudness. Test whether a preceding
waveform can veto a false second animal even when the new signal has
the second animal's expected direction and inter-tag delay.
Use no subsequent behavior. This is an offline measurement at the end
of the candidate window. No recipient prediction, reservation or outreach.

## Decisions fixed before the grid

Input is two calibrated stereo tags at 60000 Hz, channels A0 A1 B0 B1.
Accept a candidate mark on each tag's first channel, within 12 samples
of the strongest direct sample. A mark supplies a search window only.
Assume matched channels and supplied geometry in metres for both
mouths and all four receivers, constant within the event. Use mapping
B time plus supplied offset to A time. Require independent alignment
bound at most 60 samples, both wearers confirmed, history available,
and external checks of direct paths and competing sources before
reporting a wearer. Unknown calibration or missing channels abstain.
Never estimate clock zero from the tested sounds.

On A0 and B0 choose earliest maximum absolute sample within ±12.
Use centred 61-sample snippets. Reject clipping at absolute 0.999
or greater, zero energy or incomplete windows. Require absolute centred
correlation at least 0.60 between tags after best shift of B0 within
±6 samples. On each tag compare its reference snippet with the other
channel at lags −8 through +8. Require peak absolute correlation
at least 0.70. Ties take earliest lag. Compare the three measured
differences (B0 minus A0, A1 minus A0, B1 minus B0) in samples with
differences in Euclidean travel distance times sample rate divided
by sound speed. Use the best aligned B0 centre in the first difference.
Keep a source only if the inter-tag residual is within 6 samples plus
clock bound and both directional residuals within 1.5 samples. The
fixed tolerances assume tightly bounded positions, alignment and
marking. Report only a unique fit. No single-bearing inversion.

Veto a fit if either primary channel has a matching earlier waveform
18–200 ms before its candidate centre with absolute centred correlation
at least 0.75. Search all integer lags, including inversions. Insufficient
history abstains. Compare against sign of measured inter-tag delay alone
(positive A, negative B, zero abstains) and the geometry fit without veto.
Report false new B credits after an A click and every unresolved case.
A veto withholds credit, never proves echo. An unrelated animal near
a candidate position or an unseen earlier path may defeat the rule.

## Artificial controls

Run 24 draws for each condition using NumPy default_rng(5657+draw)
for draw 0–23. Sensors in the xy plane at (0,0), (0,.12), (12,0),
(12,.12), source A (0,2.4), B (12,−2.4), speed 1500 m/s. Round absolute
travel to nearest sample. All synthetic observations cover 18000 samples.
Use 61 independent standard normal samples times a Hann window,
set centre to 1 after scaling the whole snippet to max absolute 0.7.
Two pulse draws per trial, then independent standard Gaussian noise on
four channels at SD .015, gain 0.40 on each path. First emission A
at sample 900, tested emission at 14700. Treat an echo with an extra
13800 samples of delay as a 230 ms out-of-range challenge. For in-range
cases place the first emission at 9900 (80 ms). No random draws for
marking. Mark the intended arrival, test shifts of ±10 separately.

Include ordinary A and B, a true B repeating the A waveform, the same
source delayed, a specular image of A across x=13.5 (image at 27,2.4,
same emission as first), a remote third at (6,12), a third at (12,2.4)
with opposite bearing, and artificial delayed A copies deliberately
given B geometry, both polarities. For the specular case place first
emission at 13500 to preserve history. Include B-shaped copies with
an out-of-range predecessor, a faint predecessor (gain .01) and a
different pulse in the B path as a limiting counterexample. Compare
first two B-shaped copies to geometry alone. Aim for fewer false B
credits there and retention of at least 20/24 ordinary B cases. Treat
any false credit elsewhere or loss on true repetitions as a limit.

Use two reused S04 pairs on 20 May 2018 only as a separate stress
test. [Hashes](../clock-step/audio.sha256), A15/B19 and A16/B21,
Gubnitsky et al., DSWP, as in #5577. Both pairs previously inspected.
Take one pulse per clip per second 1 through 12 inclusive, maximum
absolute first difference strictly inside the second by 31 samples
on both sides, earliest tie. Demean the 61 samples, scale to absolute
peak 0.4. Use this same pulse on all channels with simulated delays
and noise as above. Repeat ordinary B and B-shaped inverted replay,
using a synthetic A predecessor for ordinary B and the extracted pulse
for the replay predecessor. No acoustic identities, raw samples or
independent encounters. Retain all abstentions. Report channel format
and missing calibration on originals. No new animal labels.

Implementation conventions before scoring. The first emission is at
9900 except in the two explicitly timed cases (specular 13500 and
out-of-range 900). Extra delay in the same-source test keeps A geometry.
The different-pulse limiting case has exactly the same observations as
ordinary B. Its label changes only to test identifiability. Set clock
offset and error to zero for the grid. For the 48 S04 templates use
draw numbers 0–47 in A15, B19, A16, B21 order. Inject with unchanged
sign on the earlier path. Vary marks on opposite tags by +10 and −10
and the reverse on ordinary synthetic events. Reject zero or nonfinite
sound speed, incomplete geometry, nonfinite samples and physically
impossible stereo peaks. The four sensor positions, assumed propagation
speed and the three tolerances are design inputs for these examples.
Geometry comparisons first report compatible sites. Naming the wearer
also requires the external checks including exclusion of other animals.
