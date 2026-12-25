# Plan · A fifth story: short gaps are noisier

Written after the scores of the [first four stories](why-plan.md) and before this one was fitted. The held-out dates have been scored once, so this step is a check of an idea and not a fresh test.

**What we saw.** No story beat a plain shared tempo off Dominica, yet neighbors are more alike there. In five-click calls the third gap is the odd one out, and in the common `1+1+3` it is the first short one.

**Idea.** Suppose each gap follows the tempo of the call, and each also carries an error of a few milliseconds, from the whale or from the marking. That error matters more in a 100 ms gap than in a 300 ms gap. Long gaps then track the tempo closely and short ones loosely. In a rhythm where long gaps sit beside long ones, neighbors look more alike than gaps two apart, although nothing links them.

**Model Noise.** Shared tempo plus independent errors whose size in ms grows as (mean gap)^g. With g = 1 it is the Tempo model, with g = 0 the error is the same number of ms in every gap. One common parameter g, fitted on the training half as before.

**Predictions**

- **N1.** For uneven rhythms Noise beats Tempo with p < .025 on held-out Pacific dates and off Dominica, with g below 1.
- **N2.** Calls simulated from the fitted Noise model, with the real groups and sizes, reproduce D for uneven rhythms: the observed D lies inside the middle 95% of 400 simulated sets, in the Pacific and off Dominica.
- **N3.** Tilt, Drift and Sections are scored again on top of Noise. Any that still beats Noise with p < .0083 (three models, two seas) is a remaining sign of order inside the call.

If N1 and N2 hold and N3 finds nothing, the likeness of neighbors needs no story about behavior, and the first page must say so.
