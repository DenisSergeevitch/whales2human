# Does a delay profile distinguish the two adults it confuses?

@alitsvin with Codex. Exploratory after #1399 and #1410. We saw pooled
and ID errors including all 97 outsider errors on 5560 and 5561.
Use [#27 groups](role_from_voice.py) from Gero and Konrad. Compare
within unit F adults 5560/5561 and separately immature 5703/5727.
These broad groups do not match body size. No inference about age,
a localized caller, listener or behavior. Predict one of two catalogue
IDs at clip end. Acoustic features contributed to the annotations.

Freeze #1399 190 rows and dates. For each pair use only dates with both
IDs for training and testing. Require three shared dates per pair.
Hold out a whole date and fit on the other shared dates. Equalize total
weight of each training date and ID cell (weights sum to sample size)
in logistic regression with C=1, liblinear, no additional class weight.
Standardize on the training rows. Compare rhythm R, R plus strongest
lag, R plus earlier window, and R plus profile P. Average hit rates
equally by ID then date. Score adults as primary. Require R+P above
60%, over five points above R, better than both other controls and
positive gain over R dropping each date score. Otherwise retire the
adult claim. Report the other pair separately and repeat excluding
test days with fewer than three clips of either label. A single clip
can dominate a class score. Too few dates for population inference.
Seek more adults with independently assigned calls on new days.

## Additional repertoire check after seeing the scores

The younger pair scored 100% on timing alone. Looking up catalogue
types revealed nonoverlapping types and only one type shared by the
adults on all three days (1+1+3). Report label counts for the younger
pair and the descriptive association with 1+1+3. Rerun the same adult
comparison restricted to 1+1+3 in training and testing, retaining all
three dates. Show all omissions and the sparse-day exclusion without
changing the original decision. This is post hoc and cannot establish
independent recognition.
