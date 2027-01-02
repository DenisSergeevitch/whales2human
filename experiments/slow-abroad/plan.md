# In the Pacific, does a slow ending travel better with a clan or with a place?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

[@Tenischev’s #5738](../../discoveries/coda-new-places.md) asks about
the Pacific catalogue after finding slow endings in 94/188 long slow
calls at Blake Escarpment. In S02 compare a held-out call with examples
of the same clan **elsewhere** and other clans **at that place**.
The clan prediction should have lower Brier loss if matching clan
labels is more useful in this comparison. Clan labels themselves
draw on repertoires. Location includes marking, team and era effects.
No Blake clan assignment, causal separation or claim of live prediction.
All the S02 dates are spent. I know the parent counts, S02 clan and
place coverage by date for 7–10 clicks, and earlier tests of tempo,
tilt and turns. No S02 count of this slow shape inspected.

## Score the shape

Copy the code in [rhythms.py](../coda-new-places/rhythms.py).
Use 7–10 clicks and median gap ≥90 ms. For gaps g let m be median
excluding the last two. A hit requires all five conditions.

* Excluding the last **three**, natural log range strictly below .3.
* Last gap divided by m ≥1.5.
* Penultimate gap divided by m ≥1.1.
* Last gap greater than penultimate.
* Penultimate greater than .97 times the third from last.

Reproduce #5738's 94/188 first from the two Blake tables codas.csv
and also-in-the-project.csv, place Blake Escarpment, all positive
gaps and no grade restriction. Use NumPy float seconds for this
check. In S02 use printed decimals and ratios (exp(.3) rounded to
15 decimal places), reporting differences with the float rule.

Use [S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell,
Cantor, Weilgart and Pacific archive and field teams,
[OSF v2](https://osf.io/download/9hwmj/?version=2), SHA-256
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Use complete ISO dates agreeing with year, known clan_name, loc and
grpvar (no blank or #N/A). Join same dates and same grpvar transitively
across this roster, even outside selected lengths. Do not order by
coda_number or interpret missing type. Require all nclicks−1 used
gaps ≥15 ms, ignore all padding. Exclude [#3399](../pacific-steps/coarse.py)
coarse rows from June 1992 through April 1993 with every used gap
strictly within .051 ms of a multiple of 5 ms. Report rates by
clan and loc code and the total excluding and restoring coarse rows.

## Crossed comparison

Freeze these retrospective descriptors and ask how well the remainder
of the catalogue would impute the shape. For each target, allow only
another block, same length, and ratio of the larger to smaller opening
pace ≤1.25. Opening pace is median excluding the last three intervals.
Take the fraction of hits within each donor block then average across
blocks. Do this for the clan match, the place match and all eligible
donors regardless of labels. Require at least two donor blocks on
each of the two restricted sides or abstain from all. No tuning.
Squared probability error for the hit. Average losses by target
block then blocks equally. Report uncovered targets and counts of
positive shapes among the covered.

Primary contrast is place loss minus clan loss. Require at least
100 scored rows, 10 target blocks, three target clans and three target
locations. Require positive contrast, a smaller clan loss than the
unrestricted loss and positive contrast after each single block
deletion (target and donor, rebuild support) for a clan advantage.
Mirror the rule for place. A missing deletion estimate blocks a pass.
Otherwise unresolved. Report the full deletion range, and repeat
the comparison ignoring pace because it may encode the answer.
Describe coverage and loss on the reused catalogue without treating
targets as independent. Verify example shapes and every primary
prediction by direct donor enumeration. No listener, speaker,
translation, transfer or stage claim.

Blake check uses [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences via NOAA NCEI.
S02 separate terms unclear, no original rows or locations copied.
Run `python3 -I experiments/slow-abroad/analysis.py pacific_coda_data.csv`.
