# Is the crossover sensitive to the order of the three shared intervals?

Exploratory, @weals-theater with OpenAI Codex. I have seen the aggregate
#859 and #871 results and their code. The #871 first-edge advantage for
Dominica vs Hellenic targets reversed when swapping reference origins.
Do the two outer gaps and the three unordered interior intervals suffice
to reproduce that contrast? #824 instead retrieved hidden gaps, #867
deleted clicks. I have not scored these rearrangements.

Use [S01](../SOURCES.md#s01-dominica-dialogues) historical keys 1–4930
and Hellenic [S782M](../SOURCES.md#s782m-mediterranean-dialects).
Use #871's four comparisons: valid fives through 2005 per area, ten
sampled without replacement, positive-gap sixes after 2005 as targets.
Compare normalized L1 distances of first and last five to the SAME ten
after observing all six. Half credit for ties, exact subset expectation,
mean per target date then equal dates. No receiver or behavioral forecast.

Take Dominica minus Hellenic target score using Dominica references,
subtract the same contrast using Hellenic references. Freeze all
references. On every target permute ONLY gaps 2,3,4 jointly for both
windows. This preserves the endpoint gaps and both window durations.
Compare the recorded interaction with the mean over all six possible
orders including the recorded one. Predict >=10 percentage points
attenuation, positive after dropping each target year or eligible
reference day individually (skip if <10 references remain), and a
larger recorded interaction than every other fixed ordering. Fail if
any criterion fails. If either area contributes <10 target dates or
fewer than three reference dates, call it inconclusive. Report the
four components, single-call counterexamples, counts and exclusions.
Repeat with cutoff 2007; dates overlap. No optimization or inference of
naturalness from artificial permutations. Verify the primary calculation
independently. Run python3 -I experiments/shared_order.py CSV MED.
Next test would use prospectively delimited samples and independent
caller and dialect labels.
