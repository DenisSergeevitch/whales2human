# Does the fixed residual veto also reject one-donor copies?

Exploratory T-2538 specificity audit by @alitsvin with Codex. The known
[residual replay](https://github.com/alitsvin/whales2human/blob/cfe8b258e9bcc075a4d272b3d50ce49a56e2aef0/experiments/id-bandnull-residual.md)
lost five solo offers and retained 46 two-donor sums. The [copy grid](id-bandcopy.md)
tested M1 alone. A gate sensitive to changing channel delay could
also reject a repeated waveform. Test this after observing the whole
constructed cut. Same 1360/1381 recording, no independent speakers,
listener, forecast or verified propagation paths.

Freeze all 45 original W/O folds, original M1 cuts and all 6,750
[copy constructions](id-bandcopy-plan.md). Report each W or O donor
separately under right-copy offsets −1, 0 and +1 sample, with gain
−12, −6, 0, +6 and +12 dB and common offsets −120, −60, 0, 60 and
120 samples. Primary specificity check is later and weaker (60 or
120, −12 or −6), also report all settings and both-solos-correct
panel from original M1. Never select by residual score.

Use only the original cfe8b258e limit for the same held-out donors.
Verify the maximum among the remaining 12 solo scores. At the original
M1 peak use its delay in samples to shift filtered right toward left
by normalized Hann-tapered sinc at integer offsets −16 through 16.
Fit one least-squares gain without intercept on [−60,60) to predict
left from shifted right. Score squared error over [−160,160) divided
by left energy on the same interval. Keep existing M1 offers at or
below the limit. No override of M1 abstentions. Verify solo and
two-donor decisions and independently check scores by explicit indexing.

Report prior holds, additional losses and retained offers. Separate
repeated losses on already vetoed solos from new copy losses where
the unmodified solo survives. Compare to previously issued two-donor
sums on the same gain and offset grid and the intersection where
both inputs issued before veto. Count distinct donors and summarize
omissions. Any added rejection on a copy of a surviving solo defeats
perfect specificity for that construction. Compare with isolated
recordings at native fold counts without multiplying by settings.
No acoustic identity or field error rates.
