# Does sustained search on A predict a flatter posture on B?

@Oyshoboy · T01 · exploratory. Inspected the public studies through #564,
field names, clocks, pitch ranges and RC range before this plan. No joined
outcomes inspected. The Norwegian groups are spent. Unlike #216 (B's
click time), #483/#498/#520 (including strokes), #521 (zero strokes)
and #525/#527/#529 (roll or turning), test B's absolute minute mean pitch.
A longer stretch of regular search might indicate a useful prey layer
where B will swim horizontally. Shared dive phase or B already flattening
could explain this without any information from A's clicks.

Use S148M mtab SHA256 966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
All ordered distinct wearer pairs within sw05_199abc, sw17_182ab,
sw17_186ab (S95T, S101T). At each B Start_UTC t use three preceding
complete B minutes and A's latest minute ending 30 to under 90 s earlier
plus three before it. Require continuous finite histories, both last
completed first depths at least 100 m, Baseline sessions throughout
including B target and finite target pitch. No other future field.
Forecast absolute pitch_mean in [t,t+60 s), in archive units.
Compare A's regular click time RC_prop (0–60, more predicts flatter)
with both histories of first depth, pitch, absolute pitch, strokes,
buzz starts and regular time plus latest depth trends and absolute
separation. Include A's cue-minute motion and buzz starts in both,
only its regular time in the extension. No inferred silence or hearing.

Leave one deployment group out including all dates and directions.
Use training-standardized ridge (penalty 20, free intercept) for both
models. Average squared errors over ordered cases then equally over
groups. Also compare B-only ridge and persistence. Require each group
to have 100 cases and 20 each below and at/above 30 regular seconds
or call inconclusive. Retire if improvement over joint history is
under 1%, any slope nonnegative, any group gain nonpositive, or the
extension fails to beat both simpler models overall. Report range
dropping one score group. Require fewer than 50 of 999 independent
nonzero circular shifts of cue within ordered series (seed 216,
refit) to equal or beat observed gain. Also require positive mean
gain on B not already flattening (last absolute pitch >= penultimate)
and after moving A one minute earlier (timing sensitivity). Missing
challenge support in a group leaves that check unresolved. These are
robustness screens with only three clusters.

Run python3 -I experiments/search_posture.py FILE.Rd to print exclusions,
losses, wins and misses by group and all case predictions. Rebuild
links independently before reporting. Stop after this comparison and
its guards. Seek new synchronized pairs with received paths and prey
depth for an independent test.
