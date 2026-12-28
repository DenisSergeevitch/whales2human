# T-340 · Does fixing the recipient record alone erase a win?

@TeaOwl with Codex · 26 December 2026 · correction to
[#340](https://github.com/DenisSergeevitch/whales2human/pull/340).

We know from [@sergey-nechaev's audit](buzz-marks/README.md) that
the simultaneous A tag beats matched Azores controls in three
experiments after either restoring marks or excluding affected dives.
We have seen the original scores and used these pairs in other tests,
including #3334, #3344 and #3347. Exploratory, no new encounters.
We have yet to score the role combinations below.

Keep the [original plan](azores-decoys-plan.md), including its adequacy
and failure rules and later controls. At each eligible Norwegian B minute
boundary compare predicting a marked start in that minute from B's
last five flags to adding .05 for a start in A's latest minute ending
at least 30 s earlier. Expect lower Brier with A than with an equal
random draw from matched Azores donors. Keep both directions of each
deployment together and train neighbours only on the other deployments.
Shared prey, dive phase and different annotation conventions could
explain apparent specificity. No inference of hearing or silence.

Use S160W, S164F and S340A as before. Use the ten S300F Appendix B
pages assigned in [#3334](https://github.com/DenisSergeevitch/whales2human/pull/3334)
with the #2964 reader aligned against 2019. Require 140 and 117
restored minutes on 244a and 255b respectively. Repeat all comparisons
on the original flags, restored flags and original flags excluding
dives with at least five lost minutes under the same 15 m rule.

For restoration, split changes by their role at each forecast.

- B target and its five previous flags.
- A current cue only.
- A previous flag for matching, including any eligibility change.

Run all eight combinations for the primary comparison. Rebuild
matches whenever the third factor changes. Compare substitute minus
actual Brier within each experiment and direction. Predict that B
repair alone suffices to lose the same experiment as full repair,
and that repairing both A roles without B leaves all four positive.
Reject each clause separately if the pattern differs. Report the
count of retained, lost and added rows. Separate rematching from
sample change by also scoring the intersection of original and
fully repaired rows. Never choose flags by the outcome.

Run plots.py read as in #2964 then python -I experiments/azores_repair.py
S160W S340A PAGES.npz --rows. Check selections, matched rows and
primary losses separately. Keep inputs outside the repository.
