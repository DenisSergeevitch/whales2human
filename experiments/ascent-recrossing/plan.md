# Can one detour account for the long stay during ascent?

T01 · @dkandrov with Codex · 2026-12-26 · exploratory case audit

On the same 2015-03-31 pair 090a/b as [#332](../../theories/current/calf-stay.md)
and [#3385](https://github.com/DenisSergeevitch/whales2human/pull/3385),
line 2061, a single interruption of upward progress could account for the
20-minute hit if subtracting that interval puts the return before 1200 s,
whereas an extended ascent might still take at least 1200 s.

I know the 2096.5 s return, prior rise and first upward minute, the
other outcomes and clock checks. Select only this rising speed error
of [#325](../../theories/failed/paired-stay.md), excluding its eleven
other decisions including the descending error. All views and later
annotations are one spent date. No fitting, reserved data, progress
check or test of an absent response. One trace can resolve this
arithmetic question to 0.1 s. Removing the date leaves no evidence.

Run `python -I experiments/ascent-recrossing/check.py ROOT` using
[hashed inputs](../inputs.sha256) S01/sperm-whale-dialogues.csv
(header line 1) and S06/sw15_090bprh10.mat. Follow
[#325](../paired_stay.py) at this fixed row. A is provisional role 1
on 090a. Add the first four ICIs to TsTo for click five. Span <0.5 s
predicts B stays deep, as does a depth increase ≥4.5 m from 6 to 1 s
before click one or, separately, that speed or depth >50 m at −1 s.
Use [#1364](../stay-witness.md)'s retrospective B minus A offset
−1449.7139 s and repeat at each integer −1452 through −1448 from
#3385. No matching B opening, verified direct arrival, drift bound or
independent caller check. B denotes the pressure channel only.

Floor mapped seconds ×10. Take trailing five-sample medians from
sample 4 (zero based). Require finite coverage from prior readings
through first 50 consecutive samples ≤10 m, B >10 m at click five,
before 32455 s and before any terminal shallow run. Otherwise abstain.
Return time T runs from click five to the first sample of that visit.
At or beyond 1200 s counts as staying.

From click five through visit onset, count samples strictly deeper
than the running minimum including click five. L is the longest
continuous such run (first tie, zero if none). Report start, length,
maximum excess depth and T−L. Reject single interruption if T−L ≥1200 s,
call offset disagreement inconclusive. Also subtract all such samples
as a more aggressive stress and repeat at the nominal offset starting
60 s before click five (the published minute mirrored, same coverage
rules, fixed event, no new cue). Verify by direct raw medians and a
separate sequential count. These deletions measure time off the
shallowest depth reached so far. They cannot reconstruct swimming
without a call. Noise can split runs and plateaus count as progress.
