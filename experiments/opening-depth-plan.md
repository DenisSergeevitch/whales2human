# Did two depth tracks change together after the same opening?

T-1493, @TeaOwl with Codex, 26 December 2026. Exploratory audit.
[The parent question](../theories/current/before-answer.md) singles
out three openings on 31 March 2015. On that same spent day, a
change of vertical separation unusually large relative to matched
paired histories could distinguish asymmetric movement from two
parallel tracks crossing a threshold together. Shared swimming or
surface constraints can still create either pattern. See the
[movement guide](../theories/current/listener-summary.md), #596
and #3406. The six crossings (16, 10 and 12 s), disputed wearer
credits, local start differences, and the later coda at 2422 and
its movement window were known. I have worked on these sensor
files. No new paired matches or separation contrasts before this plan.

Use only S19A aab40e2 and S06 v2 sw15_090a/bprh10.mat, hashes as in
#3406. Count row pairs 2058/2343, 2136/2421 and 2217/2504 once each.
Neither wearer is a verified source. Compare shared openings, with
the other whale's next listed call on each tag treated as an uncertain
wearer mark only when Focal. No inference from missing annotation.

For each opening estimate A minus B time from the median of up to
ten closest other #76 rhythm links within 900 s on A, excluding all
three openings. Require >=3, else abstain. Report offset residuals
and repeat with the opening's own lag. This retrospective calibration
can use later marks. Also test the last ten earlier links alone
within 900 s, requiring three. No training or holdout.

Use #1821 one-second pressure medians on [end-1,end), decision t
one second after the A start. Align B with that offset. At t, t-20
and t+20 compute signed depth gap A minus B. Predict an unusually
large absolute change of that signed gap over the next 20 s. Require
it to exceed the preceding absolute change and the best control's
next change by >=3 m each on all three openings, or reject that
uniform prediction on any observed counterexample. Missing controls
leave the matched part unresolved. Report directions and first 3 m
crossing times relative to issue through second 20, including whether
the same direction was already present in the preceding 4 and 20 s
before the first click. Compare crossings with first Focal marks.
Check exact integer-second ties across ten bin phases by moving both
pressure grids back together 0 to 0.9 s. Do not change event selection.

Match both prior pressure records. Take all integer A pseudo-starts
45 to 900 s earlier, align B as for the opening. Require each tag's
preceding 10 s of depths in [2,200] m ending 1 s before start as
in #1821 and no listed coda overlapping the preceding 10 s or starting
through the decision second. No gap-length ratio screen. On each tag
require prior depth within 40 m and prior four-second speed within
0.5 m/s of the opening, using medians ending 1 s before start. Rank
by sum over tags of absolute depth, 4 s speed and 20 s speed
differences divided by 10 m, 0.15 and 0.15 m/s respectively. Latest
wins ties. Require finite pressure throughout and stay 60 s inside
both files, before 32425 s on B and 36520 s on A as in #76. Freeze
matching before outcomes. Report counts, nearest histories, control
ranges, losses and every opening. Adjacent seconds are dependent.
Check how many controls remain with the parent's gap ratio [1/4,4]
on both tags. No population test or claim of an absent response.
Verify via separate enumeration and direct sensor slices.
Run python -I experiments/opening-depth.py S19A.csv S06_DIRECTORY.
