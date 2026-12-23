# T02 — Does the latest heard gap trend predict the next marked opening?

Plan recorded before reading event rows or scoring on 2026-12-22. Exploratory
only: seven already used S01 dates. The source header/hash, prior results,
open PR titles and related T02 experiments were inspected. No new encounter
is reserved. Compare #1089 (A's first three clicks and B reversal) and #512
(relative ending of a repeat predicting which role returns). Here the cue is
the last two **observed** gaps at a fixed landmark, not the completed coda's
annotated ending; the target is the direction of B's first two gaps.

Use S01 at its pinned digest. One primary tag per date (106a,114b,119a,061b,
078a,085a,090a); other same-day views screen disputed role-1 assignments:
equal count and all ICIs within 2 ms flags both. Local role 1 is B, other
nonzero role is A; labels are not independent localization. Abstain on
disputed credits, equal-start ties, competing other-row marks within 2 ms,
and possible opposite-role copies with matching full ICI vector. These
post hoc annotation exclusions cannot certify direct arrivals or attachment.

A's immediately preceding marked start is B, with three measured clicks
and its third click strictly before A starts, within 8 s. At fixed A onset
+1.0 s define cue from latest two observed gaps (at least four clicks
observed; use only marks through landmark, not nClicks/end as features).
No marked start intervening before landmark, no previous B mark at or
after A onset. Require first following marked start to be B more than
250 ms after landmark and no more than 8 s after it. Score first two B
gaps, never skip intervening calls or treat missing follow-up as no response.
Use only a fixed release cutoff where published (flag minus 30 s).
History: B preceding log gap ratio, A first log gap ratio, lag A−B, count
of starts in previous 8 s and A observed click count. Fit standardized
ridge (penalty 10, intercept free) to B's next log gap ratio, train all
other dates. Add only log(last observed gap / preceding observed gap).
Expected positive slope; latest observed slowing predicts a slower opening.
Primary equal-date MAE in log units, compare baseline, simply repeating B's
ratio and the identical baseline + cue. Also rotate cue within recording
and A role, preserve other features and refit with seed 20261222, 499 draws.
Require >=30 targets on >=4 dates, improvement >=0.02 log units over
baseline AND persistence, positive slopes each fold, positive fixed-score
leave-one-date-out gains, rotation tail <=.05 with >=20 movable rows.
Otherwise retire the forecast if support floor met; if not, inconclusive.
Challenge via 500 ms rather than 250 ms lead, no target reuse, report
per-date estimates, row locators, exclusions, misses, and bootstrap-like
exact date sign-flip description (not independent biological inference).
Confirm using an independent reconstruction of timing/ratio on selected
rows. No continuous audio, independent whale localization, verified
reception, prior motion, or shared environmental measurement: even a pass
is only a local-role annotation timing candidate, not a listener discovery.
