# Can a fitted opening cue beat an ending from a similar start?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

At click four of a call with seven marked clicks, predict a binary
property of the next three gaps. In [T-963](https://github.com/DenisSergeevitch/whales2human/pull/963)
the minimum separation of opening shares helped predict a unique
assignment against every training ending in four comparisons. The
Caribbean extension in T-952 lost. What if each donor has to match
the tempo and shape of this opening? Apply exactly the same control
to the two rare deletion questions in [T-968](https://github.com/DenisSergeevitch/whales2human/pull/968).
Those questions lacked Dominica support. All five archives have
been seen. The new donor comparisons and external deletion counts
have not. No inference of order copying or animal identity.

Use S01 DominicaCodas and S02 Pacific separately for training. Keep
the T-963 date gates for S782M Mediterranean and S03 Galápagos,
and the T-952 FULL S28V rule for Caribbean (exclude calendar dates
from all four CSVs). Repeat Pacific fitting without dates containing
GAL or blank locations. Six valid positive gaps, seven clicks where
counted, at least two usable records per date. One row per marked call.
Compare three fixed tests:

- Single. Use T-963 ridge with and without the minimum separation
  among the first three gap shares. Expect a larger separation to
  increase the chance that exactly one of six assignments to the
  next three shares minimizes absolute distance.
- Both and Tolerance. Among gaps a,b,c compare imbalance (absolute
  log ratio) in a+b vs c and a vs b+c. Does even the worse result
  beat the better (Both) or the worse (Tolerance) original neighbor
  imbalance? Use this opening flag to predict the same future flag.
  Keep T-968 history and expect a positive slope. No real deletions.

Compare training-scaled ridge 10 with free intercept and clipped
probabilities to history, training frequency and matched donors.
For each test opening take the closest opening in each training
date by squared Euclidean distance on three log gaps in seconds,
ties by file order. Pair the test opening with each of their endings,
average the binary result over dates. For a pace-only diagnostic
match on log total instead. Also report unconditional ending averages
using the same date weights. No outcome enters donor selection.
Average Brier equally over test dates. Report day losses, worst
misses, omissions and 9,999 paired fixed-loss date resamples (seed
45963). Recompute matching and labels independently.

Each panel needs 30 calls, eight nonmodal cues and eight of each
outcome, on five or more dates with variation in each measure on
at least five dates. Both sides must qualify. For Single, require
both training archives on each of S782M and S03. S28V is a separate
challenge to the previous failure. For Both and Tolerance, test the
extension from S02 to any supported external panel, showing sparse
S01 fits descriptively. Preserve the original transfer verdicts.
Retire the corresponding new superiority claim for a supported
nonpositive slope or a tie or loss to history, frequency or matched
donors. Advancement needs at least two supported test archives,
1% improvements with positive lower bounds and omission gains,
and wins on supported no-GAL repeats. Otherwise open. No correction
for exploratory selection. Future confirmation needs fresh dates.
