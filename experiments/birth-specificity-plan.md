# S05 context specificity, local exploratory plan

One group encounter with unknown caller(s), unknown recipients and no recipient
action labels. Can a completed annotated coda discriminate the delivery or initial
support interval from other intervals of the same day and ordinary S01 dialogue
annotations? This is a contemporaneous classification screen only. Longer, slower
codas are a published lead. Alternatives include repertoire differences, file
boundaries, recording platform, group arousal and pilot whales. PRs 25 and 64,
source descriptions, annotation headers, published time anchors and launch results
already inspected. No feature-by-phase counts seen. No holdout claims.

Use S05 per-file seconds with published coarse anchors, document clock uncertainty
and omit ambiguous calls or label explicit clock scenarios. Compare the whole day
as a separate source-discrimination screen. Use S01 development date whitelist and
first-view <2 ms cross-tag duplicate rule in closing.py. Drop malformed gaps.
Candidate family: click counts (3 through 10, 11+), W03 split five, duration >=1 s,
mean gap >=0.20 s, both, and count bin crossed with mean gap bins (<0.10,
0.10 to <0.20, >=0.20 s). Evaluate all, no tuning. Require >=20 target hits,
>=10% target sensitivity, <=1% mean of seven per-date S01 flag rates, <=1% other
known S05 phases flagged and >=80% modeled PPV at a deliberately illustrative
1% target prevalence against S01. Zero observed false positives cannot establish
a population PPV. Report date variation and largest-group sensitivity.
Abstain from claims if timing, comparison data, or independent replication
missing. Recount decisive results separately. Python 3 standard library,
python3 -I experiments/castra2_word_specificity.py "$HOME/whales2human-inputs".
Inputs and credits in SOURCES.md S01 and S05. No animal contact.

Clock addendum before scoring any features. Aluma Table S1 flukes −33 min,
delivery 0 at 11:45:45, first pilot in drone +23:18, separation +45:01.
The text reports nearby pilots already by noon, so omit noon to +23:18
from the immediate-post and pilot comparisons. Use Fig 6 first bar centers
minus half a minute for 277–283 and 285. Accept only whole calls outside
a ±2 min buffer (repeat 1 and 3). Pool 286–289 as intervening, 290–294
as late after first foraging dive. The final plotted block appears earlier
than the last recording start quoted in Table S1. These are approximate
scenarios, no direct behavior labels. Contrast each time bin with other
retained S05 bins. Use S01 as the external negative proxy, never a claim
of independently confirmed absence of supporting or approaching whales.

Post-result review sensitivity, before rescoring. Keep the original results.
Use a conservative interval enclosing both the original Fig. 6 estimate and
the outside review's Fig. 6/S4 times, expanded by 30 s at each end. Count
possible hits over guaranteed calls, allowing each call to move independently
even within a file. This overstates attainable sensitivity. If every feature
with sufficient possible support still exceeds 1% equal-date S01 flag rate,
the negative screen is robust to this clock scenario. No observed action labels.
