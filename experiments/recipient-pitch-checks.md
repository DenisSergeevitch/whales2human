# T01 · Checks after the first run

We froze the [plan](recipient-pitch-plan.md) locally before scoring
(local commits `c18ed51` for the plan and `8d03e92` for the first fit).
Publication followed analysis. The [first public commit](https://github.com/weals-theater/whales2human/commit/29eb62146bf09208c8f504948edb17906a321f26)
has the same file tree as the local plan commit.

The forecast missed its target. On 42 events, adding tempo to history gave
6.146825° vs 6.385559° MAE. Gain +0.238734°, below 0.25°. The seeded
shift tail was .500. The apparent benefit reversed without March 2 and
without interleaved calls. No change to the prediction, sample or cutoff.

The independent recount also examined horizontal crossings, alternative
spacing conventions, repeated prefixes on other tags and all 3,600 cyclic
assignments. Include those diagnostics in the replay. They reuse the
outcomes and cannot rescue the rule. These are checks, not new hypotheses.

Two remaining vulnerabilities to check, before looking at their scores:

1. Does S01's local role convention agree with an explicit focal flag?
   Compare each primary prefix with the [Assayag et al. reannotation](https://doi.org/10.1080/09524622.2026.2684665)
   by tag, onset and each first-four gap within 2 ms. Require a unique
   match with Focal = 0. Tabulate unmatched, ambiguous and contrary credits.
   Show the same model on that subset if different. The two tables share
   field records. Agreement cannot validate a waveform or prove hearing.
   Only the column names, sample format and tag inventory have been
   examined in the additional table.
2. Could one sample of clock uncertainty change the result? Repeat the
   entire selection and both fits with all sensor indices displaced by
   −1 or +1 at 10 Hz. Keep acoustic decisions and spacing unchanged. The
   positive offset is a diagnostic only, never a live forecast. This
   cannot remedy an unknown gross clock error or a reflected path.
