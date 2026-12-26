# Two checks after the failed forecast

26 December 2026 · [T-3419](https://github.com/DenisSergeevitch/whales2human/pull/3419) · No new decision rule.

I have seen the 304 measured outcomes, losses for both directions of the bet and the number of unmeasured outcomes. The loss with the bet exceeded that with the reverse bet. This already fixes the sign in the first check. Neither calculation can upgrade the [planned verdict](plan.md).

1. **Was the vote just too large?** For p = motion, v = cue − p and y the increasing-bearing indicator, a constant fraction a of the vote saves exactly `a L − a² Q` in Brier loss, where L is the weighted mean of 2v(y−p), Q that of v². Use the original nested weights on measured cases. Also show the equal-case result and deletion of each scored block in turn. No refit or clipping. Only interpret a between 0 and 1. This is a sample property, not a population bound.
2. **How much could lost follow-up matter?** For each unscored issue impute first the binary outcome least favourable and then the one most favourable to the fixed vote. Take the smaller and larger loss savings separately per issue, then use the same nested weighting across *all* issues, restoring empty dates and blocks. This measures sensitivity to hypothetical outcomes on the binary scale. It does not assert that a tie has a true direction or a lost track continued. No assumption of missing at random or physical compatibility across windows.
