# Can an intervening record screen anonymous false links?

Exploratory @alitsvin / Codex after pcmpast 126905051 (#2503).
#2198 tuned pseudo-absence thresholds on changing galleries.
Tailgate compared known nonmembers on the enrollment date, and
#2128 and #2130 removed references. Here require an all-time high
against the **same frozen gallery** without selecting nonmembers.
No source, listener or behavioral inference.

Use [pcmpast's full-history verifier, dates, natural A<B folds,
features and offsets](id-pcmpast-plan.md).
Require training strictly before A with both cross-day classes,
reference clips on A, queries on B and at least one intervening
date. Keep #2141 components together and verify disjointness.
Use all supplied clips without reference, intervening or query
label selection. Repeat removing original mixed-name components
from all dates as an explicitly retrospective sensitivity only.

Keep #2503's per-query .80 gate (unique raw maximum beating every
training clip) and adjusted winner. Add one veto. The maximum raw
logit against individual A clips must strictly exceed every such
maximum among all intervening clips. Record rank 1 + number of
intervening maxima >= query maximum. Use the same fit, features and
A in both directions of comparison. The raw maximum needs no estimated
offset. This avoids comparing a query to centered scores fitted on
their own calibration examples. Also tabulate raw winners for the
same slots. No new threshold, fit or same-day statistic.

As a separate check on centered maxima, reserve the latest intervening
day exclusively for calibration and earlier intervening dates for
offsets. Require both. Use the same strict record criterion with
the same offsets applied to calibration and query maxima. Compare
against .80 on these identical folds using this same centered winner.
In each panel show a diagnostic matched number of .80 issues by
descending raw maximum per date pair, ties by lower clip. This
comparison alone uses the full query batch. The primary raw veto is
monotone within a fold and should coincide with that control.

Count available dates, clips and components for calibration, queries,
absence from A by label, issues, correct links, wrong links, abstentions
and components reached. Report dropping February 1 as reference,
each B omission and 5130 support. Require fewer absent issues without
losing hits overall and without February 1 to suggest usefulness.
Calibration may contain matches, days and names recur, and a record
rank is not a calibrated error probability. No fallback on unsupported
pairs. The original outcomes have been examined.
