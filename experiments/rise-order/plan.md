# Is the forward order advantage specific to the current call?

[#4003](https://github.com/DenisSergeevitch/whales2human/pull/4003)
warns that even a substitute rhythm can beat its reversal in a movement
test. On the same 68 windows as [#3937](https://github.com/DenisSergeevitch/whales2human/pull/3937)
on March 19 and 31 and April 1 2015, a larger advantage for the real
call would distinguish call-specific order from a generic preference
for forward timing. This is a new diagnostic on spent data.

Predict for forecast 2729 that actual order beats reversed order and
that its gain exceeds the mean gain for the two matched borrowed calls.
Require both margins above 1e-10 m and parent support, both on the full
panel and after dropping only the third March 19 score as in #3772.
Any failure defeats the prediction. Report each date on the full panel.

Use the net rise endpoint from #3937, four seconds from one second
after B's marked ending floored to tenths. Preserve the motion features,
reference, intervening history, training and single-path projection.
At test time reverse only the four gaps in the current five-click call,
preserving duration. Apply the same transformation to each donor's
current gaps. Keep original donor assignments. Compute absolute error
with reversed gaps minus that with forward gaps, separately for each
call. Average donor differences within case, then average each contrast
within dates and equally over dates. No refitting after omission.
A model trained on natural calls can dislike artificial reversals even
when timing is unrelated to the outcome. Donors are a diagnostic, not
exchangeable randomizations.

Keep ten batches of 100 joint predictors by five horizons by four
related contrasts (actual and borrowed, full and omitted). Reproduce
parent gains, verify reversal against raw gap order, independently
recalculate and stop. No replacement model. A response test needs
independent paired dives with continuous synchronized audio and depth
and verified sources and arrivals.
