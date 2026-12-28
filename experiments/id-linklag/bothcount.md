# Three marks restored coverage but admitted substitutes

With different positions lost, four marks never issued a decision.
Three marks recovered 5,985/7,320 trials from A and 5,988/7,320 from
B. The smallest gain was 3,458/4,320 (80.0 percentage points) in each
direction on 31 March 2015. With equal positions lost, correct decisions
rose from 1,423 to 1,715 of 1,830 in each direction.

The [safety criterion](both-plan.md) failed on 29 April 2014. With
different losses and the reference available, B made three wrong
decisions. Hiding the reference produced three replacements under
different losses and one under equal losses in each direction. All
other dates had zero substitutions. These trials repeatedly remove
marks from the same calls, so counts cannot estimate independent risks.

Run `python3 -IB experiments/id-linklag/bothcount.py sperm-whale-dialogues.csv`
with S01 and [near.catalog](near.py). The [recount](bothcount.txt)
uses every surviving alignment once per distinct row pair and scenario
after unioning the permitted deletion sets. The final column counts
queries recovered in every scenario of that stratum.
