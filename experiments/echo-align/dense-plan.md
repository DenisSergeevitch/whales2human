# Does removing the spacing assumption restore coverage?

Exploratory after [the spacing stress](taps-plan.md) retained zero
aligned echo calls at both changed spacings. Keep all [primary rules](plan.md)
except fit and predict with every integer tap from 0 to 32 inclusive,
covering four intervals up to eight frames. Use the same ridge rule
(.001 times trace divided by column count), same independent alignment,
same original six-frame fixed scenes for disjoint calibration but
recompute scores for this method. No spacing estimation from the tests.

Use the same generator and noise, fixed and drift, for spacings 5,6,7
already inspected. Reserve one new unequal pattern [0,4,13,19,32]
for a shape check. Keep weights in the original order in every panel.
Compare the original five taps against dense on the new pattern too.
Require at least 150 of 200 echo calls (three quarters) and at most
ten false calls in every drift condition, including the unequal pattern.
Report failures without adjusting the ridge or thresholds. Arbitrary
channel mixing, delays outside the fitted range and real reflections
remain open. No new donor or recording.
