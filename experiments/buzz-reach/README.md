# Replay the travel-time check

[Prediction and limits](../../theories/current/buzz-reach.md) · [Frozen choices](PLAN.md) · [Raw model scores and all shifts](results.txt) · [Independent count](check.txt) · [All speed changes](speed.txt)

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) by Alec Burslem, Patrick Miller and Saana Isojunno, with the Norwegian field and acoustic audit teams. [OSF deposit](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0. Download [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) outside the repository. Set F to its path. SHA-256 22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9, 320502077 bytes. No coordinates or input tables included.

Python 3.12.3 and NumPy 2.6.0, from the root. Set D to a writable temporary directory. No manual matching.

```sh
set -e
d=experiments/buzz-reach
sha256sum -c "$d/repo.sha256"
python3 -IB "$d/test.py"
python3 -IB "$d/score.py" "$F" > "$D/results.txt"
diff -u "$d/results.txt" "$D/results.txt"
for name in check speed
do
  python3 -IB "$d/$name.py" "$F" > "$D/$name.txt"
  diff -u "$d/$name.txt" "$D/$name.txt"
done
```

Expect 315 delay intervals, 1260 history cases and empty diffs. The [parent replay](../buzz-opportunity/README.md) checks the source eligibility and old forward scores. All readers use the pinned primitive columns without executing R objects. The main program calls @ormeilu's [T-4291](../buzz-wait/README.md) and @gdjjsi728-afk's [#4606](../buzz-opportunity/audit.py), with the [#3847 reader](../tagged-course/norway/table.py) for positions. The check shares those input readers and uses [#4606's independent prefix check](../buzz-opportunity/check.py) to rebuild eligibility, spherical unit vectors to obtain distances, rational probabilities and exhaustive binary choices to confirm all three dates' errors at seven settings and both outer endpoints. Same analyst and recordings. It does not independently replay the 204 shifts.

## Reading the files

- In results.txt, sent counts issues with a marked A end in the past 30 s. Too early counts these issues where **none of those particular ends** could have arrived strictly before issue at the proxy delay. Arrival can instead reflect an older end. The case fields are A, B, seconds since B's first minute start, actual start indicator, delay in ms, emission and arrival flags, history, emission and arrival probabilities. Gain is comparison error minus arrival error. Fraction is the share of the comparator's date-weighted loss on decisions where the probability changed. Outer endpoints allow different choices when the same cue appears in multiple predictions.
- Check.txt includes further diagnostics added after scoring. Among eligible past moments count whether the split has both flag values and whether an increased-risk update applies. Check late ends with the shortest permitted distance and fastest speed. Also allow speed alone to vary independently between moments. Each change line gives A, B, seconds, outcome, two flags and three forecasts as in results.txt, omitting the delay.
- Speed.py was added after scoring. At fixed distances exhaust all different **recent** flag configurations as one common speed varies from 1400 to 1600 m/s. A buzz of age a ms qualifies at rounded delay d when a−30000 ≤ d < a. A transition at integer k occurs at speed 1000 times distance in m divided by (k−0.5). Test all such in-range thresholds for k = a or a−30000 positive, both speed limits and one midpoint between each consecutive pair. Distances are treated as the exact binary numbers returned by the geometry routine. Fractions preserve endpoint ties to even. For each changed decision at 1500 m/s also omit only its score, keeping the fitted probabilities and other histories fixed. This is an influence check.
