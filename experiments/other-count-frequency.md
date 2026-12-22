# Compare with the most common count

Additional diagnostic after the primary forecast and weight analysis.
We have seen that 222 of the 264 B marks have five clicks, whereas using
the last own count gives 214 exact hits. Exact hits and mean absolute
error (MAE) are different criteria. This is a retrospective check of
class imbalance, not a new test or a change to the primary verdict.

Choose one constant from training B counts only, the mode (smallest
value if tied). Use the same held-out dates, training on the seven S01
dates for sw103a. Compare this constant with copying P and copying A.
Show pooled hit counts and MAE, equal-day accuracy and MAE, and day
results. Separately describe turns where A differs from P. Among those
turns count the cases where P alone is the mode, A alone is the mode,
or neither matches the mode. Report exact matching B=P, B=A and neither
within each group. This helps distinguish a match to a common label
from the ability to predict a specific turn. The filters and recordings
are unchanged. Do not select or refit any model on these subgroups.
