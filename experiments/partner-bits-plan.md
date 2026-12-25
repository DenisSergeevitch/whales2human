# Does an earlier opening save bits across the next voice's sequence?

20 December 2026, @eugeneasib with Codex. Exploratory, local plan before
computing this score. We already used S01 and sw103a in earlier questions
about overlap and shape, including #225. Both samples have been inspected.
See also #38, #99, #204, #223, #235 and #242. Here we freeze the earlier
voice's information at the next voice's onset and score every stopping
decision from click 2 through click 7, with no updating from later sounds
of the earlier voice. No claim of independent field replication.

## Data

Use Project CETI / DSWP S01 sperm-whale-dialogues.csv at 7228c8e,
only development dates, one selected tag per day in chronological order:
sw106a sw114b sw119a sw061b sw078a sw085a sw090a. As in #225 exclude
role 1 B if another tag's role 1 on that day has equal count and all
corresponding gaps within strictly 0.002 s. Separately evaluate sw103a
on 12 April 2016 only from Assayag et al. S19A retagged table at aab40e2.
Confirm Whale=1 agrees with Focal=1 there. Verify original SHA-256s.
No other transfer rows and no spent S01 dates. Within full REC, use
TsTo and consecutive ICI fields, sort by onset then CSV row with header
one. Fail on invalid times or nonpositive intervals in a used sequence.

Take each putative wearer B (role 1) with at least two clicks and no
disputed credit. Require the immediately preceding marked onset A to
have a different role, with both onsets unique, 0 < B1 − A1 <= 10 s.
Require A's click 3 strictly before B1. Never skip an intervening mark.
No later A count, offset, intervals or clicks in features. Local roles,
ties, echoes, prior annotation and receiver paths remain limitations.
This predicts continuation conditional on an observed B beginning.
A missed mark or the end of a labelled coda does not imply silence.

## Score and fixed model

At each observed k = 2 through min(7, nB), predict whether nB > k.
A call reaching 8 is censored at 8. Score binary log loss in base two
for each k, sum over that B, average per date, then average the dates.
Positive gain = loss(H) minus loss(F), in bits per eligible B. Also give
pooled averages, day totals, k-specific contributions (zero contribution
for a step not reached), after k=2, individual wins/losses (1e-10 tie),
best and worst examples. These are held-out predictive savings under
two fitted models. They do not measure true mutual information, language
or bits transmitted between animals.

Fit a separate model per k. H sees log first B gap, log most recent
observed B gap and log mean B gap through k, all in seconds, log(B1−A1),
count of prior marked starts within 30 s before B1 including A, and
two features for the most recent prior B in that window. Use the
number of that prior B's clicks already marked strictly before B1,
capped at 8, and a flag that such a history is available. If absent or
that previous B has disputed credit, use two zeros. Do not skip back.
Use log = natural log for features. F adds log of A's first gap and
log of its second divided by its first. These stay fixed for all k.
The timing, prior B and current B features in both models address
ordinary tempo, shared activity and common lengths. In an additional
baseline fit intercept only, by k.

For each held-out S01 date fit on all remaining S01 dates. For sw103a
fit once on S01 alone. Within each k give training dates represented
at that k equal total weight, scale weights to sum to training row count.
Standardize using training-only weighted population means and SDs,
using scale 1 below 1e-10. Minimize weighted logistic negative log
likelihood (natural log) plus 0.5 times squared slopes and two pseudo
observations of weight 0.5 each, one per class, at zero standardized
features. No other intercept penalty. If no training rows, predict 0.5.
No hyperparameter search. Use stable log probabilities.

## Guardrails and decision

Show all whole-date sign flips with ties included (1e-10 on sums) and
delete each date from the evaluation of fixed predictions. This is a
descriptive symmetry check with overlapping training sets. Compare
fixed predictions at A3 at least 0.1 s before B1, only two local roles
in the entire REC, and after the full A ended strictly before B1.
For an offline negative control rotate both A features together by one
eligible turn forward (use next, wrapping) within the same full REC
and A role, sorted by B onset. Exclude singletons. Refit H, F and the
rotated F on identical subsets using the same folds. Never deploy this
control as a forecast. Test the alternate explanation of a bad H by
comparing with the intercept model. Verify independently with a second
implementation. Keep prediction tables private.

Fewer than 80 turns or fewer than four dates with 5+ turns is inconclusive.
With adequate S01 support a nonpositive primary gain fails the prediction.
A candidate requires at least 0.02 bits per turn, sign diagnostic <=0.05,
positive gain after every deletion and on each guard, beating intercept,
a win over H and rotation on at least 40 rotating turns over three dates,
and positive sw103a gain on at least 10 turns. Otherwise positive evidence
is inconclusive. The single extra date can never establish replication.
Use new independently assigned and continuously verified recordings next.
