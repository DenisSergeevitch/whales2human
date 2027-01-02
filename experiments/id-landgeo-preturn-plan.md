# Post-result check before the reported turn

The original joint score fell below chance on 5 and 6 November.
After seeing this, restrict both training and evaluation to AMAR384
filename dates strictly before 5 November 2019, the change in
[#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968)
allowed for by #3512. Refit the single rotation excluding each test
date as in the [original plan](id-landgeo-plan.md). Keep all other
rules, all three geometry scores and the same summaries. This subset
cannot isolate a turn effect or supply independent evidence.
