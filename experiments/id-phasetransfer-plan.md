# Does the frozen waveform gate transfer to annotated synchronous stereo?

Exploratory external measurement check after
[#2155](https://github.com/DenisSergeevitch/whales2human/pull/2155).
[#914](stereo_caller_label.py) used stereo delay and [#1453](id-stereo.md)
assigned supplied endings to two prefixes. Here independently detect
each channel, rank all second-channel peaks against a single first
peak, and use agreement with a shared table mark for evaluation.
No channel similarity enters that reference. Annotations can use
the same audio. A common recorder clock makes time a strong baseline.
No independent biological truth or caller inference.

## Support already examined

The [#1535](id-outsiders.md) 2007 S07 stereo channels were nearly
copies. Of 33 Remote recordings only CETI22-027 is stereo and the
first ten seconds have channel correlation .992. The two bottom
landers in [#1600](id-twoarrays.md) lack independent per-event links
on a shared clock. Use only #914's 218 S07/S19A sw061b 120 kHz
crops on March 2, 2015 and supplied 30 s activity clusters. Before
any audio scoring, padded intervals formed 148 components with 146
complete first rows. Check both channels are live and consult the
original channel documentation. If median absolute whole-crop
zero-lag correlation >=.99 or any exact channel copies, report a
dependence audit only. Describe channel lag variability but never
select on lag or agreement.

Join closed intervals [start−.5, start+Duration+.5] transitively
over the 218 in measured time. Keep earliest start (then clip number)
per component, only if its interval row is complete. Further exclude
both sides of any exact repeated nonconstant 10 ms pulse cut across
these retained files after filtering, checking every A and B detection
at the original peak. Report counts and limitations. No context or
crop reuse across component tests.

## Frozen comparison

Convert each entire retained stereo crop to 48 kHz by polyphase
2/5 resampling. Use [#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149)
zero-phase order-four Butterworth 3–20 kHz filter and absolute peaks
at least 8 MAD/.67448975 with 50 ms separation. Keep peaks with full
[−5,+11) ms context. A query is the unique A peak within 96 samples
of a complete row mark projected by round(48000 × (.5 + elapsed)).
Exclude any such mark within 16 ms inclusive of any other supplied
mark on sw061b. Use **all** retained B detections in the same crop.
Target is the unique B peak within 96 samples of the same table mark.
Report unmatched A marks, A queries without a target and gallery sizes.
Require at least three B candidates to issue on intact lists and four
originally to test target removal. Report unsupported counts separately.
Compare time alone, nearest B within 144 samples of A, abstaining on
ties. Use no query time for waveform or spectrum.

Use unchanged #2155 waveform and spectrum, no calibration on S07.
Waveform distance is one minus maximum absolute normalized demeaned
correlation of the 480-sample A cut beginning 96 samples before the
peak with each 480-sample B cut centered likewise shifted by every
integer −144 to +144 samples. Spectrum is cosine distance of Hann
magnitudes at 3–20 kHz on unshifted demeaned cuts. Use strict relative
best-to-second distance gap > #2155 frozen cutoffs, first-place
credit shared on ties. With target removed rerank under same rule.
Report matched issue counts by ranking spectrum gaps within crop to
waveform volume and sharing boundary ties. Report all clusters,
drop each cluster and report rates weighting crops equally.

Require >=30 linked queries in >=10 disjoint crops over >=3 activity
clusters, else inconclusive. Require waveform agreement >=90%, recovery
>=25%, <=10% masked issues, strictly more agreements than spectrum
at matched volume overall and on each cluster deletion. Judge
unmatched issue rate only with >=10 unlinked queries and require <=10%.
Clock-only performance bounds any practical claim. Shared circuitry,
annotation selection and a single tag limit transfer interpretation.

## Replay details before transfer scoring

Use the [#2155 revision](https://github.com/alitsvin/whales2human/tree/517a2771a29c8007fb07edadfb23737456080d70/experiments)
relative gap (second−first)/second, zero on a tie, strictly greater
than .2769037594651947 waveform and .20457400070136805 spectrum.
Also report raw channel standard deviations, correlation and the
per-crop signed lag maximizing absolute whole-file correlation at
integer offsets −5 through +5 native samples (no use in matching).
Report counts only for S19A annotation support and use ordinal
query numbers for derived outcomes. The surviving crop choice is
made before peak detection and the three-candidate minimum applies
equally to all methods. For any matched spectrum quota ties at
zero gap report shortfall rather than issue on a tied best.
