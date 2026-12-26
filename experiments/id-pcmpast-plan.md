# Can earlier unrelated clips estimate a candidate's logit offset?

Exploratory @alitsvin / Codex. pcmcenter dd40a784e used the other
query-day clips to estimate popularity. #2198 tuned a historical
threshold and #2213 subtracted rivals. Here no score, offset or
decision for an individual query may depend on any other query
from that day. Verify anonymous ranking, no behavioral forecast,
independent source attribution or live deployment claim.

Reuse [pcmnext's #2221 fit](id-pcmnext-plan.md)
and all 36 unmasked A<B pairs on the same nine 2005 dates and
231 #1754 clips. Bind original #2141 components and hold whole
dates. Require both cross-day classes before A. Train on all
dates strictly before A and score individual A clips as references.
For each reference subtract the mean model logit over all clips
strictly between A and B (primary), or over training clips (overlap
diagnostic). Equal clip weights. Compare to raw on the identical
slots. No intervening day means no independent intervening estimate.
For each pool also check oracle removal of all components containing
each reference's own label before averaging, requiring at least one
remaining clip for every candidate. Only this diagnostic uses
reference labels. Unfiltered offsets may include the same name.

To examine training overlap, repeat on the single latest date C
before A as offset pool, both with C included in fitting and with C
held out of fitting. Restrict this contrast to folds with training
support before C. Use the same C clips, compare both raw fits and
both adjusted fits, and report changes in offsets. This tests
sensitivity to reuse and changing fits, not a pure estimate of bias.
Require no #2141 intersection among A, B and offset dates and
between independent pools and training. Never substitute overlapping
scores for unsupported independent estimates.

Compare forced winner (max logit, lower clip ID for tie) and ranking
on identical per-query acceptance slots of each raw fit (unique
maximum raw probability >=.80 beating every training clip). No
test-day quota, recalibration or centered probability threshold.
Report coverage, hits, incorrect, withheld, absent-name issues,
date pair, 5130, concentration and leaving each B date out of
summaries. Primary descriptive promise requires a forced hit gain
overall and on every omission and no hit loss on identical accepted
slots. Report February 1–2 separately and count supported offsets
for all date pairs. Known test results make this a sensitivity check.
