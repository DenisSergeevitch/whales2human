# Matched recovery outside ongoing calls

[Report](../../theories/current/remote-matched.md) · [Plan](plan.md) ·
[Stricter diagnostic](witness.md) · [Primary output](output.txt)

From the repository root, Python 3.11+ standard library only.

```sh
python3 -I experiments/remote-matched/bounds.py
python3 -I experiments/remote-matched/check.py
python3 -I experiments/remote-matched/witness.py
```

The first command verifies [the #3704 summary](../remote-phase/output.txt)
by SHA-256 and prints [output.txt](output.txt). Each row headed by a
block gives the all-pair ratio, gain over equal and gain over reversed.
Training ranges include all supported training sets, even if the held
side has no hits. Gains exclude those cases. The second program starts
from independent file transcriptions, enumerates surviving training
cells first, and checks equality of all 21,632 B10 hit tables. Expect
pooled limits 0.638554 and 1.363636, B10 gains −64.836583 and +1.510547.
The last program reuses the first enumeration to find two compatible
examples with 18 training pairs and gains +0.057528 and −1.935550.
No downloads, manual labels or external dependencies. Tested with
Python 3.15.3. These are bounds from published counts, not a reconstruction
from [S62R](../../SOURCES.md#s62r-remote-codas) audio.
