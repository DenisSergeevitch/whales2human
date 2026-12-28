# Does removing the same number at random prevent as many substitutes?

After seeing 9 → 7 early substitutions, no change on later dates and
no shifted edges, add a size-matched control. Fewer candidates can
by itself reduce the number of choices. The shifted-time comparison
does not account for that. No size-matched scores seen.

Use the frozen early nested, late early-trained, and both 15° scores
from [the gate](id-landgate-plan.md) and [later](id-landlater-plan.md)
plans. In each intact list remove as many candidates uniformly at
random without replacement as the screen removed. On the list with
the linked target hidden, instead match the number removed by the
screen **after** masking. Do not equate the two list sizes. Keep
the original rankings, thresholds and folds. Enumerate all subsets
or compute equivalent exact probabilities. Report expected intact
correct and wrong decisions, holds and expected hidden assignments.
Also compute the probability of at most the observed number of hidden
assignments under independent uniform deletions per query by convolving
the Bernoulli distributions. This finite-list diagnostic is conditional
on the selected labels and observed list sizes. It is not a population
significance test. No new rule or claim of improved accuracy.
