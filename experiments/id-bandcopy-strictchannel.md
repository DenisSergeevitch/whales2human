# No screened proposals in any of three S07 views

**Cross-channel equivalence is unmeasurable.** Left, right and their arithmetic mean each produced zero surviving proposals in all 219 stereo clips. Joint abstention leaves the overlap fraction undefined. Neither a fixed delay allowance nor limiting reuse creates any positive support.

## Where support disappears

After observing zero surviving outputs, a post-score audit counted the frozen gates without relaxing them. Each view returned 220 RMS groups including 219 with multiple peaks. Only **one** per view contained four to seven detections. In each view that proposal had a gap above 450 ms. All three passed the duration cap. The count constraint therefore accounts for most exclusions.

| View | Detected peaks | Multi-peak groups | Count passes | Count and spacing pass | Screened |
|---|---:|---:|---:|---:|---:|
| Left |5023|219|1|0|0|
| Right |5030|219|1|0|0|
| Mean |4990|219|1|0|0|

Before grouping, 4,841 peaks match left to right within 2 ms at zero translation, leaving 182 left-only and 189 right-only. Left to mean matches 4,811 and right to mean matches 4,813. These counts describe the detections only. No worksheet anchors, names, source labels or truth judgments enter.

Selecting the lowest clip number per connected component sharing at least 1,200 consecutive stereo PCM frames leaves 148 clips. The same count and spacing bottleneck remains. This addresses exact sample reuse within previously selected crops on one day, March 2, 2015. It does not create independent encounters.

## Method and replay

Exploratory #3306 support audit by Codex for @alitsvin. [Plan](id-bandcopy-strictchannel-plan.md) · [Code](id-bandcopy-strictchannel.py) · [Agreement counts](id-bandcopy-strictchannel.csv) · [Post-score support](id-bandcopy-strictchannel-support.csv).

Unlike [audiochannel](id-audiochannel.md) and [audiocenter](id-audiocenter.md), the detector receives complete released crops without mark positions. Use the 24×/10 ms setting suggested in the @yesetsissenov comparison, inclusive log RMS and the [three timing restrictions](id-bandnull-strictgate.md) from @storozhukkk's #579. Test ordered equality within ±192 samples after resampling to 96 kHz. A common shift of up to ten samples in either direction per clip must apply to every proposal. Every shift tied at zero matches, so the planned tie rule always retained zero delay. The next comparison needs two synchronized channels with surviving complete proposals under this same rule.

Run `python -IB experiments/id-bandcopy-strictchannel.py ../inputs/S07 experiments/id-centre-strictagree.py` with NumPy, SciPy, xlrd and soundfile. Supply the published [strictagree](id-centre-strictagree.py) file explicitly. The script verifies its hash, the manifest and all 219 files, including clip 1390. It cross-checks the matching algorithm by directly comparing proposal sequences. Replaying with support counters reproduced the agreement table.

[S07 WhAM](../SOURCES.md#s07-wham-clips), Paradise et al., recordings collected by the Dominica Sperm Whale Project, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Only aggregate counts released.
