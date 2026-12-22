# Can the first click be recognized in time?

@yes-i-like-pina-coladas with Codex · T02 · [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
at 705154db, May S04 arm. Exploratory. Before this plan I read #737's
counts and code, #740, #762, #794 (including its May 23 miss and disputed
rows), #829, #837 and earlier work including our #398, #485 and #602.
These observations have been used many times. No fresh outcome or audio
scores computed for this study. Public inputs retrieved separately.

## Prediction and failure

Does an acoustic estimate of a **nonwearer first click**, without the
test clip's other-voice labels or later samples, improve prediction of a
new annotated tag-wearer start? Shared activity, ordinary clicks, or
retrospective assignment of overlaps might explain the labeled association.

1. Independently reconstruct #737 on the 27 May launch worksheets (S04,
   Gubnitsky et al., 2018 observations). Check 258 intervals, 248 starts,
   53 exposed vs 28.14 at equal own elapsed time, fitted HR 2.10 and
   date-held-out gain. Preserve that comparison. Repeat with sw140b
   19/21/26 used only to flag competing assignments, then excluding
   140b/27 and 143a/8 as in #794. Report echo/credit ambiguities.
2. On the 17 sheets with binary roles after those two exclusions, issue
   forecasts every 200 ms from file time 3 s, latest wearer onset 1–8 s
   old, full next 200 ms of audio required. Target any new marked wearer
   start in that next bin, including final opportunities without a return.
   Give both models earlier wearer marks. No other test labels in audio
   features. Estimate first-click likelihood per 10 ms frame from sound
   through that frame only (level, spectral shape, impulsiveness and
   preceding background/activity). Learn on the other date from annotated
   nonwearer openings vs remaining frames. Use leave-file-out detector
   scores within training for the downstream fit. No waveform after the
   decision, no need to observe click two. Test by swapping May 20 and 23.
3. Fit ridge logistic models. Baseline uses elapsed time, prior wearer
   pace/counts, recent acoustic levels, background and transient activity.
   Add the maximum detector score in the band 0.2–0.8 s before the decision.
   Predict lower mean log loss on **each** held-out date and at least
   1 nat saved per 1,000 forecasts averaged equally over dates. Require
   at least 30 target starts per date and above-chance frame ranking
   (AUC > 0.5 each date), otherwise inconclusive. Failure on either date
   retires this forecast. A positive candidate must also beat moving the
   band 1 s earlier and retain positive average gain omitting the busiest
   tag. Show per-file deletion sensitivity, false alarms, misses and
   examples. Freeze implementation before scoring. Replay from the
   repository with python3 -I experiments/audible-start/run.py DATA
   where DATA/S04 holds the pinned 30 worksheet/FLAC pairs.
4. Compare with supplied opening labels on identical clocks. Check
   recent wearer clicks, reversed order (future cue as offline control),
   source disputes and matched off-mark audio. Independently recount
   the primary comparison. Keep changes and unsuccessful controls visible.

These are two dates only. The receiver is a recorder. A first click
landing there does not establish a direct path, individual, hearing,
or reaction. No synchronized motion for these May clips verified.
Audio level is a noise/activity control only. Missing marks do not imply
silence. No translation or discovery upgrade follows from this test.
