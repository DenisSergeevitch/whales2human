# Neither transfer changes a labelled choice

Training before 5 November and scoring later yielded 16/42 for both
rules (13/38 primary, 3/4 shortlist). Training later and scoring earlier
gave 35/101 for both (29/88 primary, 6/13 shortlist). No labelled
minute switched, so the leave-date-out gain disappeared under this split.
The early-trained policy did switch two of 17 issued later unlabelled
minutes. Their outcomes are unknown. Reverse transfer switched none.

This diagnostic reuses the #3311 reference and its selected shortlist.
It measures extraction agreement. The two directions share data, and
only the forward direction trains on past dates. Reproduce [counts](week.txt)
with `python3 -IB experiments/id-blepolicy/week.py`. The train column
names the fitting period and all counts refer to the opposite period.
