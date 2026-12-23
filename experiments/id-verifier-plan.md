# Can cross-date pair verification reject missing catalogue names?

@alitsvin with Codex. Exploratory reuse of the S07 recordings and S01
links already examined in #1399, #1407 and #1410 including its peak
median addendum. At clip end predict S01 IDN or abstain. A supervised
same-ID score might combine rhythm and click delays more selectively
than a single peak, multiclass confidence or nearest profile. Similar
body sizes and shared channels may still produce false matches. No
recipient, response, independently localized caller or future horizon
is observed. S01 helped select anchors and acoustic cues may have
influenced its labels. Only the predictor features come from audio.

## Frozen sample and inputs

Replay [#1407](id_unknown.py) at b75edfeab with its pinned parents.
Require 231 labelled clips, 142 closed hits and the same 190 test clips
on Jan 23, 26 and Feb 3, 7, 17, 18 of 2005. Keep the original overlap
checks and eligibility. Use no other recordings. For each held date
hide each scored ID present in turn from every gallery date. Exclude
the whole test date and hidden ID before forming training pairs, scaling
or fitting. Retain all other gallery labels including 5130 if present.
Require 15 folds, 190 missing trials and 393 dependent known controls.

For each clip divide successive #1399 matched audio peak gaps by their
sum and right-pad to nine with zeros. Append the 30 #1399 autocorrelation
profile bins and integer strongest lag in samples. Use coordinatewise
absolute differences of two clips. Compare against strongest lag distance
alone with identical fitting, pooling and gate.

## One fixed decision rule

Use every unordered gallery clip pair from different dates once.
Allocate half the training weight to same-ID and half to different-ID,
equally among observed unordered ID pairs within each class (including
self pairs), then equally among clip pairs in each cell. Scale weights
to sum to gallery clip count. Use weighted feature means and population
SD (replace zero SD by one). Fit binary L2 logistic regression with free
intercept, C=1, lbfgs, tolerance 1e-9 and 2000 iterations. Stop on missing
class or failed fit. Report training support.

For each candidate average predicted same-ID probabilities over gallery
clips within each date then equally over its dates. Issue the unique
highest mean if at least 0.80, a fixed four-to-one score under balanced
training with no calibration claim. Abstain otherwise. No threshold sweep.

## Failure and reporting

Require pooled known precision >=90%, correct known names / known trials
>=25% and names issued / missing trials <=10% jointly. Empty precision
fails. Report both models' right, wrong and withheld known names and false
accepts by date, omitted ID and actual ID. Repeat pooled rates dropping
each held date's scores without refitting and flag any reversal as unstable.
Shared clips, dates and names preclude independent trial inference. A pass
would warrant testing on new dates with independently confirmed callers
including unenrolled whales. A failure retires this rule on these data.
