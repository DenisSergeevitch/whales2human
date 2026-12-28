# Does a second delay history improve a hidden arrival forecast?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory. [#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332)
found two back competitive on these same five dates.
[#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349)
fit more pairs with two paths on sw090 using the entire conversations.
If two recurrent delays help beyond mere alternation, a forecast averaging
over possible switches should beat both a one-history model and fixed
alternation **before** the counterpart onset is revealed. Test the full
predictive density so a second guess costs probability mass. No path or
animal labels observed. No recipient, behavioral horizon or silence claim.

## Sample

Follow [input and date rules](../hidden-arrival/plan.md) of T-3332,
S19A aab40e2 and #3074 986269c, both already seen. S01 overlaps.
Use all S19A links including partial, unique at both ends within an
unordered tag pair (count before filtering). Header line 1. Run catalogue
direction and reverse separately. Group by both (Tag, REC, Bout) triples.
Date groups sw119, sw078, sw090, sw091, sw133 as there. No new dates.
Order by visible TsTo then line. Require visible nClicks >=3 and all
n-1 ICI finite positive. End = start plus their sum. No pulse filter.
At end of visible series hide counterpart start. Among eligible rows
starting within preceding 30 seconds inclusive and ending strictly
before visible target start, take latest six in block. Abstain with fewer
or any tied history starts. Use only their onset lags y = 1000 times
(counterpart TsTo minus visible TsTo), ms. No slope adjustment. Catalogue
and block selection already used both tags. This is conditional masking,
not live validation. Repeat excluding targets if any selected counterpart
end is missing or >= counterpart target start, and separately take all
visible starts strictly earlier within 30 s regardless of completion.
Report date counts, largest block deletion and worst target.

## Forecast

Use a Student t with 3 degrees of freedom at scale s (ms). Mix equally
over s = 0.25, 0.5, 1, 2, 4, 8, 16. For each s and each of six transitions
from history 1 through target:

* One predicts from latest y at scale s.
* Alternation predicts from two back at scale s, using latest at 8s
  for the first transition only.
* Flexible starts in state A. Switch independently with constant
  probability p, averaged equally over 0.25, 0.5, 0.75, 0.9 per window.
  Center on last y in destination state at scale s. For first visit
  to B center on latest y at 8s.
* Reset has identical switch priors and stay rule but every switch
  forgets the old level and uses latest y at 8s.
* Mixture of One and Alternation gives each half the prior mass.

For each model divide joint density for all six transitions by joint
density for the first five, summing over states, p and s **before**
division. First y conditioned on. Natural logs, higher better. Also
compare Flexible to the mixture of One, Alternation and Reset with
equal prior masses. Keep Flexible only if mean log advantage over
every rival is positive (>1e-9) in both directions with equal weight
per scored date (equal targets inside), overall and deleting any date,
and positive on a strict majority of scored dates per rival and
direction. Need >=3 dates with >=5 targets each in both directions.
Otherwise retire this rule here or report insufficient coverage.

## Calibration and stop

On the observed forward windows generate synthetic lags in block order
using each of One, Alternation, Reset, Flexible at fixed s=1 and
p=0.25,0.5,0.75,0.9 where applicable. Start at zero, carry state across
all eligible rows in block, independent t innovations. Reuse masks and
histories including omissions. Count forward passes, date-deletion
failures, and mean log gains. Separately simulate One plus independent
Gaussian reading errors SD 1, 2, 4 ms on each lag as a rival. Run
at least 2,000 independent panels per setting with fixed seeds, increase
in complete batches for rare false wins within compute budget. Report
Monte Carlo error and actual counts. These are operating characteristics
under named models, never biological probabilities. Independently
recompute observed scores. Stop without retuning.
