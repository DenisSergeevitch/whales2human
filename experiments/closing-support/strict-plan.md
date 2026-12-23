# A distinct decision after the #998 contributor study

The direction and exclusion results at 768 h, all reported stress
tests and all-group error reversal are known. Direction at +100 ms
does not certify a value over +100. The parent practical boundary
is strict. Check directly whether the **same** bounded rule applied
to excess over .10 has useful power when the effect is .15.

Use #998 commit 2e533af417cfc87ced46bfe8177e9176b27fd5cc.
Keep 384, 768, 1536 and 3072 hours and 1, 2 and 4 per attempt.
Regimes are ordinary optimistic, ordinary conservative, concentrated
conservative. Fresh synthetic draws only. At 768 hours compare
0, .05, .10, .125 and .15 seconds. At other budgets compare .10
and .15. Preselect 20,000 trials per cell, seed family 50108.
Preserve the group, yield and support definitions. Report separately
positive, below .10 and over .10 using threshold 20 and factor
1+.45 times the oriented group contrast to each boundary. Compute
the last log product over active groups, correcting for missing
groups. Simulate an independent direct check at 768 h on the
conservative grid. No simultaneous coverage. Use same 80% lower
Wilson screening convention with 6% upper conditional error screen
at the boundary. Do not tune the factor, combine data, change the
older verdict or claim actual support for a .15 shift. In the
ordinary conservative model .15 is already the maximal mean.
