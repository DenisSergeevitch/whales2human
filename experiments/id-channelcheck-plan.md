# Does one hydrophone pair reproduce delay groups on the other pair?

After [first-pair screen f3c99cc3a](id-channelcheck-support-plan.md)
and before scoring channels 3 and 4. All 53 prefixes retrieved,
49 decodable for 15 s, 1,136 peaks on channel 1, 651 paired peaks.
Exactly five dates pass. Jul 3 and 4 are only 2 h 20 min apart.
No pilot dates or OpenWhale events. This tests consistency of acoustic
signals in the same archive, without verified tracks, identity or species.

[#1570](id-adeonline-plan.md) relied on tracks using all channels.
[#1600](id-twoarrays-plan.md) and [#1608](https://github.com/DenisSergeevitch/whales2human/pull/1608)
linked tracks across recorders. [Paired cut](paired-cut-plan.md)
used separate Watkins pairs to support timing. Here the first pair
alone defines two sets of marks. Different clicks train and test their
discrimination on the second pair. Same clock and selection remain
shared. A reflection or a change of noise can create apparent groups.

## One choice per qualifying date

Freeze the eligible two-bin pairs in the first-pair support screen.
Take the pair maximizing the smallest of four group-by-half counts,
then largest total count, then lexicographically smallest lower edges.
Use every selected mark. Independently of channels 3/4, label a mark
by its channel 1/2 bin. Never use channel 1/2 delays in prediction.

At each supplied time on channels 3/4 take the same filtered 128-sample
channel 3 cut and normalized correlation with 4 at integer shifts -8
through +8. Use the best lag (first maximum). No new peak detection,
quality selection or rejection. Report shares meeting .60 descriptively.
Simple comparisons use log RMS of that channel 3 cut, and a nearest
early time rule (equivalent to always choosing the last early group
for all later times). No clipping or spacing retuning.

On each date compute early medians of the feature in each group.
Predict late marks by nearest median, giving ties half credit.
Score mean recall across the two groups, then equal dates. Separate
baseline for timing uses the nearest individual early time. Report
pooled counts too. For a temporal control shift all late waveform
cuts together by 0.25, 0.50, ... 7.25 s modulo the late 7.5 s, wrapping
sample indices in that half. Keep early references and original labels
fixed. Show all shifts, their mean and date omissions. Check whether
any early/late cuts overlap on the raw timeline. Filtering uses the
whole 15 s as in selection. Also combine Jul 3/4 with equal weights
as one date block and omit both. No claim of independent dates.

Require >=70% equal-date delay accuracy and >=10 percentage point
advantages over each baseline and mean shifted delay, positive gains
after every date deletion and excluding Jul 3/4 together. Report
failure without changing the rule. No listener or species claim.
