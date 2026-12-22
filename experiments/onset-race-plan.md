# Which comes first, a wearer start or a vertical reversal?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

At an S19A nonwearer start with no wearer start in the preceding second
including now, another nonwearer start 0.2 to 2 s earlier may predict a
wearer start before sustained vertical reversal. Roles are local. No caller
identity, cue receipt or response is assumed. Unlike #539 or #643, the
outcome is the order of a recorded movement and a vocal event.

Use the 12 reused S06 deployments and trimming of #453. At least 15 s
history and 10 s forward coverage. Condition on the next wearer start at
0.3 to 8 s (468 possible windows, 62 exposed on only four dates in the
inventory). Also report an all-start sensitivity including no return as
no win and dropping only immediate returns below 0.3 s. Require absolute
one-second trailing pressure slope at least 0.1 m/s at onset. Reversal time
is the first tick with opposite sign held for five consecutive ticks.
Omit ties within 0.1 s. Compare history (signed and absolute slope,
one-second change, depth, elapsed since prior wearer capped at 15 s and
wearer start count in 15 s) with added binary earlier-start flag.
Leave one date out, standardize on training data, ridge 1 with free intercept,
clip to [0,1]. Average Brier equally by date. Rotate exposure by half each
date's rows, report each omission and 95% paired date interval on fixed
predictions (10,000 draws). Verify event order and fits independently.
Fewer than six dates with both classes of exposure preclude a conclusion.
Otherwise reject a nonpositive slope or improvement, require positive lower
bound, superiority to rotation and same sign in sensitivity for support.
