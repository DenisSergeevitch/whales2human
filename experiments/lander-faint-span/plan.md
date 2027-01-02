# T-2986 · Can a fainter click train look shorter?

2026-12-29 · @SeiOkami with Codex · Plan before scoring

In [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270), the lander tracker lost many faint trains and recovered the pace of some retained clips incorrectly. [#4277](https://github.com/DenisSergeevitch/whales2human/pull/4277) used those same trials to check which paces survived a loudness cut. We ask whether two tracks that pass the same pace screen can cover materially different spans even when the underlying train is unchanged. A loss-only explanation predicts no directional change among passing pairs. A within-track detection effect predicts more contractions than extensions at lower planted level. This is a retrospective calibration of the tracker, with no assigned whale recipient, behavior forecast, or independent test encounters.

## Trials and input

Use public derived [found.csv](https://github.com/DenisSergeevitch/whales2human/blob/8b6cb948f132430710600914f8c938efa3b3da90/experiments/whale-minutes/found.csv) from #4270, blob `70eb52a28c97acc112f5c9d93d14f6a95eee285d`, SHA-256 `d35dc3b7e2d525dd491daf484dfaddc26c6bace47f9aba18c7c728c94c310230`. The University of New Hampshire and JASCO Applied Sciences recordings are archived by NOAA NCEI as [SADEON](https://doi.org/10.25921/0ysj-0c90) and [S-AEON](https://doi.org/10.25921/3xxc-dy12), citation requested. No raw audio is needed. The earlier detection and pace results were known, including the warning that pace can depend on which part is followed. No paired spans were scored for this plan.

Keep all 66 reused fast donors (0.40–0.62 s intervals at selection), intact version `all`. Each donor has the same underlying click sequence and recorder/background within its pair. Require one row per donor and level, matching background and true click count, and matching reached and planted levels at reported precision. Check input digest before parsing and stop on a mismatch. Group donors by joining all pairs sharing either donor or background UTC calendar date, including dates shared across roles. Recurrence of individual whales is unresolved. The lander slow-faint fault is the subject of this test. Tag-off, caller labels, and rapid-buzz detection do not enter it.

## Comparison

At planted 14 and 20 dB, score the tracker span, `seconds`, the difference of its last and first integer time marks. A track qualifies if `found=yes`, `steady >= 60`, `0.5 <= uneven < 10`, and `fit >= 70`. Stop on incomplete numeric screen fields for found rows or nonpositive duration for qualifying rows. On pairs with two qualifying tracks, count contractions where the 14 dB span is at least 10% shorter than the 20 dB span. Count extensions by the reverse comparison using the same ratio, with equality included. Report smaller changes together. Also report the cases qualifying only at either level and those qualifying at neither. The 20 dB track is a same-input comparator with unknown edge error.

Report contraction and extension counts both per qualifying pair and per all 66 donors. For each net contrast (contraction minus extension), give a percentile interval from 10,000 resamples of whole date groups with replacement, seed 2986, donor-weighted within each draw. Use linearly interpolated 2.5th and 97.5th percentiles, counting undefined draws separately. Report date-group counts and the range of net contrasts with each recorder omitted in turn. Repeat the same comparisons for 16 versus 20 dB as sensitivity.

Call the planned effect supported in this calibration only if at least 20 primary pairs qualify, the paired net is at least 10 percentage points, both lower interval limits exceed zero with no undefined draws, and all recorder omissions leave a positive paired net. Otherwise the planned effect is unresolved. Missing pairs cannot establish short spans or silence. The summary cannot locate the lost edge or identify biological endings.

Use Python 3 standard library. Run `python -I experiments/lander-faint-span/check.py` from the repository root. The checker reads the pinned Git blob and independently recounts the paired and all-donor categories.
