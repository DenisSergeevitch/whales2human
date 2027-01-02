# Replay the wait to a listed buzz

[Result](../../theories/current/buzz-wait.md) · [Plan](plan.md) · [After scoring](follow-up.md)

Use Python 3.11+ with its standard library. Save Burslem, Miller and
Isojunno's [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
outside the checkout. See [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
for credit and CC BY 4.0 terms. Credit the Norwegian field and acoustic
audit teams. The reader checks both hashes in the plan, then reads
primitive columns only, following [T-2648](../click-imprint/intervals.py)
and [T-3404](../paired-effort.py). No R objects or code are loaded.
Set D to the external directory and run from the repository root.

```sh
python3 -IB experiments/buzz-wait/score.py "$D/experiment_clean.RData" "$D/pairs.csv"
python3 -IB experiments/buzz-wait/check.py "$D/experiment_clean.RData"
python3 -IB experiments/buzz-wait/clock.py "$D/experiment_clean.RData"
```

[Expected scores](output.txt) · [Clock and separation checks](clock.txt).
The first command reports total and retained minute counts and label
counts per deployment, then exposure and follow-up counts. The optional
CSV gives every scored match in seconds from B's first minute start
and waits in milliseconds (30000 for no listed start). The two loss
columns can count both arms of a lost match.

The second command should print
`verified risks, recent and stale pairs 725 82 69`. It shares the
primitive reader. A second calculation clips events at issue, rebuilds
RC continuity backwards and compares each matched time and both waits.
It also challenges the main eligibility code on every eligible prefix
with a new B buzz exactly at issue. Both programs were written by
the same agent. No manual classification or new recordings.
