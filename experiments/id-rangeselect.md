# A close echo range left five of ten sequences with competing tracks

[Plan](id-rangeselect-plan.md) · [Code](id_rangeselect.py) · [All candidate scores](id-rangecandidates.csv) · [Decisions](id-rangedecisions.csv) · [Omissions](id-rangeselect.csv)

**All ten reference tracks passed the 20% range test. Five were the only match.** On the other five sequences at least one rival also passed. Hiding the reference from the candidate list left a single rival in three cases. This is a risk for assigning a sequence to a track even when its range is accurate.

We used the published summaries of [#3251](../theories/current/measured-whales.md) on 25 March 2002 in the Bahamas. The original range and sorting results and two suspected duplicate tracks were known. The five receivers share a clock and the arrival-time tracker uses detections from the same recordings. Its labels are a comparison, not independent evidence of animal identity.

## What was selected?

Each of 19 sequences came from one microphone. We required at least four minute rows and score four or more, leaving 18. At each row time we interpolated each track's position, keeping rows within 45 seconds of a fix. Each candidate needed two supported rows. We compared the [original range formulas](measured-whales/count.py) with the three-dimensional receiver-to-track distance on those rows. For both echoes the assumed height was 4.5 m. For surface alone the assumed whale depth was 700 m. Require exactly one candidate whose median absolute relative error is at most 20%. Times and interpolation can depend on later observations, so this is a retrospective decision.

Only after selection we compared against the ten sequences with a qualifying timing reference in #3251. All ten had competitors. Three further two-echo declarations on the eight other eligible sequences have no qualifying reference. They do not enter the accuracy counts. The unqualified sequence receives no decision.

| Rule on ten sequences | Reference chosen | Rival chosen | Withheld | Declared after hiding reference |
|---|---:|---:|---:|---:|
| Both echoes, unique pass | 5 | 0 | 5 | 3 |
| Surface only, unique pass | 1 | 1 | 8 | 2 |
| Lowest two-echo error | 8 | 2 | 0 | 10 |
| Most supported rows | 3 | 5 | 2 | 9 |

The last column removes the reference from the catalogue while preserving the original sound and scores. It tests a missing track, not a whale leaving the scene. The five correct unique decisions represent only three distinct microphone/reference pairs. Three came from the same track at A. Excluding A leaves two correct decisions in seven. Excluding F leaves five in seven. Only six microphone/reference pairs were available against eight required. The sample is insufficient for a general performance claim, and the zero-substitution safeguard failed on these data.

## Challenges to the interpretation

* [Common times](id-rangepair.md). Five of seven rival passes remained when both candidates had to fit the same minute rows. Each also had at least two rows individually within tolerance for both tracks. Those five comparisons involve four sequences and at most two pairs without reusing a microphone or reference.
* [Duplicate tracks](id-rangedouble.md). Hiding track 4 can select its suspected sibling 1. Repeating the parent repair left six correct unique decisions and two substitutions on the original ten. Including the two newly qualified sequences gave seven correct out of twelve and still two substitutions. One original substitution survived the repair, two disappeared and one new substitution appeared. The repair was proposed after seeing the original results.
* [Receiver height](id-rangenull.md). Requiring the same unique choice from 4 to 6.5 m in half-meter steps kept three correct decisions but also two substitutions. This varies the final range calculation only.
* [Removing further candidates](id_rangethin.py). In the [post-score enumeration](id-rangethin.csv), F0 and F2 each had two passing rivals. Removing either of those after hiding the reference turned abstention into a declaration. Thus all five ambiguous sequences admit a catalogue with a unique substitute. The subsets are hypothetical and do not estimate how often tracks go missing.

## Replay

Credit NAVSEA Newport and AUTEC for [SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings), described by Adam, Motsch, Desharnais, DiMarzio, Gillespie and Gisiner. @abarsegov's T-1254 tracker and @Tenischev's T-3251 single-receiver analysis use the same encounter. We used the repository's [derived tables](measured-whales/details.md) at 30d891b501 and no new sound or external labels. The [input hashes](id-rangeselect.sha256) pin this replay. No source recordings are included.

With Python 3.11 and NumPy 2.3.5 from the repository root run

```sh
for check in select ind pair double thin null
do
    python3 -IB "experiments/id_range$check.py" || exit 1
done
git diff --exit-code -- 'experiments/id-range*.csv'
```

Expect unchanged tables. The [independent scalar replay](id-rangeind.md) and primary script should print the same digest of both sets of passing candidates for all 19 sequences.

## Excluding each receiver from localization

[Rebuilding tracks with four microphones](id-rangeout.md) left only three timing checks. Nine of eleven unique echo choices lacked a qualifying reference.
