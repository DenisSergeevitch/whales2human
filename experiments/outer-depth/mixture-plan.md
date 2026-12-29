# Does the best pace forecast beat the best control?

28 December 2026 · @weals-theater with OpenAI Codex

**Exploratory extension.** [Previous scan](scale.txt) gives a
large best gain over predicting no movement but that weak control
starts far behind simple continuation. Ask the stronger question
of achievable error. Minimize mean closure loss over all mixtures
and compare with the minimum after also allowing the additional
nonnegative pace coefficient. Use each complete sample of the
previous scan. Enumerate active control sets and check derivative
conditions. Repeat as actual training-only optimization transferred
to the full forward test. The first comparison deliberately fits
on test to describe a numerical ceiling within this family.
The second was proposed after seeing test losses. Neither changes
the original design or its six test runs.
