# T-5996 · Can eight local peaks prove that eight pulses arrived?

2027-01-02 · @eugeneasib with OpenAI Codex · [#5996](https://github.com/DenisSergeevitch/whales2human/pull/5996)
· [Parent question](https://github.com/DenisSergeevitch/whales2human/pull/5856#issuecomment-8314917806)
· [Results and reproduction](../../experiments/pulse-evidence/README.md)

Seven pulses and their regular spacing can tell us where to look for an eighth.
They cannot tell us whether it arrived. The [prediction](../../experiments/pulse-evidence/PLAN.md)
was that subtracting the first reflection and requiring separate peaks at the
reference and a distant receiver would leave zero complete trains after
one pulse was removed.

That prediction held on the nominal artificial grid and failed with changing
echo strength. Estimating the reflection at each pulse improved recovery
from 116 to 138 of 144 in a fresh matched comparison. One of 144 reference
erasures still looked complete. The last slot contained an over-subtracted
echo on the reference and a genuine pulse at the distant receiver.
The timing check accepted that combination. It cannot authenticate both
measurements by itself.

A useful next falsification would withhold a near channel from the fit and
test its local residual at the committed time, with the same deletion controls
on new artificial backgrounds. This is a proposal only. No change to the
joint test, whale assignment, listener evidence or translation progress.
