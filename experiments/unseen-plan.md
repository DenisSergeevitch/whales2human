# Does opening diversity predict how many unfamiliar shapes remain?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Within one Pacific site and date, observe 20 randomly sampled codas.
Predict the fraction of a disjoint random 20 whose opening shape was
absent from that sample. Repeated unfamiliar shapes count each time.
I expect Shannon entropy to improve the Good–Turing singleton estimate
even after calibration. Singleton frequency alone may already capture
rare shapes. This tests inventory coverage. Row order supplies no clock,
caller assignment, recipient behavior or evidence about hearing.

Use [Hersh et al. S02 v2](https://osf.io/download/9hwmj/?version=2),
SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Dates and timing have been studied repeatedly. [#625](https://github.com/DenisSergeevitch/whales2human/pull/625)
forecast tempo across dates, [#203](https://github.com/DenisSergeevitch/whales2human/pull/203)
examined mixtures. We counted 66 earlier and 43 later site-days before
testing this rule. Check unique (date, grpvar, coda_number), complete
ISO date, five or more marked clicks and four positive gaps. Code the
three adjacent changes as shorter (new/old <0.90), stable (0.90 to
1.10 inclusive), or longer (>1.10) using decimal comparisons. Keep
site-days with at least 40 calls. Use 100 seeded draws of 40 without
replacement per group, first 20 observed. Draws are dependent.

Fit on dates through 1999 only. Predict with (1) f = fraction of
20 calls with singleton shapes, (2) least squares on intercept and f,
(3) same plus empirical entropy in bits. Weight dates equally, then
sites and draws equally. Clip predictions to [0,1]. Test on dates
from 2000. Report mean absolute error with the same weights. Repeat
excluding GAL from both periods and refit. Challenge (3) by permuting
entropy within site and singleton count across later dates, independently
within each draw index, 999 times. Give the unmoved support and treat
this as a specificity diagnostic only. Check predictions independently.

Require ≥10 train and ≥10 test dates in each panel. Report paired
95% intervals from 10,000 test-date bootstrap draws given the fitted
models, gains after each test date deletion and example misses. With
support, no gain over either rival in either panel retires this rule.
Require ≥0.02 absolute error reduction against both in both panels,
positive lower limits, positive gain on every omission and lower error
than 95% of the shuffles. Otherwise inconclusive. No threshold tuning.
