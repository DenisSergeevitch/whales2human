# Does a younger caller's rhythm become less variable over years?

**Inconclusive. Every one of nine year comparisons depends on a single
date at one or both ends.** The [plan frozen in 09dda2654](rhythm-maturation-plan.md)
required three callers from two units with at least two dates at each
end of a transition. Zero qualified. The descriptive mean fell by
.011617 L1 units per year across four callers. Oedipus went the other
way. A duration check reversed Spoon's sign.

@alitsvin with Codex · [Replay code](rhythm_maturation.py).
This extends the same-day contrast in
[#1183](https://github.com/DenisSergeevitch/whales2human/pull/1183)
on known recordings. [#27](role_from_voice.py) examined variety and
[#324](age-direction-plan.md) examined type use. Here each comparison
holds both caller and type fixed. No dates were reserved for prediction.

## Annual dispersion

For each coda divide its four gaps by their sum. Average L1 distances
between all unordered pairs on one date for one caller and type, then
average dates equally per year. Parentheses give contributing dates.
The last column averages successive changes divided by elapsed calendar
years. Missing years remain gaps.

| Caller and type | 2005 | 2007 | 2008 | 2009 | 2010 | Annual change |
|---|---:|---:|---:|---:|---:|---:|
| Scar F 1+1+3 | .067419 (4) | — | .065867 (1) | — | .066627 (2) | −.000069 |
| Scar F 5R1 | — | — | .099998 (1) | — | .040292 (1) | −.029853 |
| Oedipus J 1+1+3 | — | .060272 (1) | .082197 (3) | .092987 (1) | .063724 (1) | +.001151 |
| Spoon U 1+1+3 | — | — | — | .114232 (1) | .099820 (1) | −.014412 |
| Spoon U 5R1 | — | — | — | .128568 (1) | .091606 (2) | −.036962 |
| Canopener U 1+1+3 | — | — | — | — | .138236 (2) | — |
| Canopener U 5R1 | — | — | .123946 (1) | — | .110003 (3) | −.006971 |

No 2006 cell, Thumb cell or Oedipus 5R1 cell qualified. Six of nine
changes were negative. Scar's decline comes almost entirely from 5R1.
Oedipus rose twice then fell. With consecutive years, averaging changes
cancels the intermediate values for that caller.

## Checks

Average types equally within caller, then callers equally. Keep the
original transitions even when a check drops an intervening year, so
no new transition replaces a missing one.

| Annual change | Transitions | Scar | Oedipus | Spoon | Canopener | Mean |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 9 | −.014961 | +.001151 | −.025687 | −.006971 | −.011617 |
| Consecutive years | 5 | — | +.001151 | −.025687 | — | −.012268 |
| Strict #27 ages | 4 | — | +.021925 | −.025687 | −.006971 | −.003578 |
| Five calls per cell | 6 | −.015872 | +.001151 | — | — | −.007361 |
| Similar durations within pairs | 9 | −.018677 | +.010104 | +.020105 | −.030842 | −.004828 |
| Matched durations across years | 8 | −.017703 | +.007182 | −.042753 | −.003367 | −.014160 |
| Change minus adult change | 7 | −.014274 | +.002648 | — | −.016420 | −.009349 |

Strict ages restrict Scar to 2005 and Oedipus to 2007–08. Duration is
the sum of gaps. Within pairs require longer/shorter ≤1.10. Separately
match each earlier pair to later pairs by the same ratio on pair mean
duration. Average matches first within later date then across dates,
then differences across supported earlier pairs within each date and
across dates. No earlier Spoon 1+1+3 pair matched. Only 29 of 222
earlier Scar 1+1+3 pairs matched for 2005–08.

Adult references span both years in the same unit and type, with equal
adult weights. Pinchy covers Scar, Knife covers Canopener and Laius
covers Oedipus, joined by Sophocles in 2008–09. No reference spans
Spoon's years in either type. On those seven supported transitions the
younger mean was −.006927 versus +.002421 for adults. Dates and activity
can differ within the same year.

Leaving out one caller gives −.015873 to −.006927 and leaving out one
date gives −.017275 to −.006424. Dropping 12 February 2010 flips Scar
to +.003010. Dropping 23 March 2008 removes all three Scar transitions.
These ranges measure sensitivity. Shared calls, dates and year endpoints
preclude treating pairs or transitions as independent trials.

## Coverage and replay

Of 4,388 older marks in Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
2,443 were five-click 1+1+3 or 5R1 with positive intervals. Remove all
four marks repeating an exact same-day vector, 1,549 unknown IDs and
55 without eligible labels. All 354 younger and 481 adult marks agreed
with the units from [#27](role_from_voice.py), based on Gero
[S27G](../SOURCES.md#s27g-gero-thesis) and Konrad
[S27K](../SOURCES.md#s27k-konrad-thesis). Two younger singletons and
five marks in a single-year type left 347 calls in 24 cells on 18 dates
and 4,298 within-cell pairs.

Caller annotations lack independent verification here. Without channel
or time information we cannot exclude near duplicates, resolve bouts
or assess changing attribution quality. Selective identification,
activity and recording conditions could all change dispersion. These
observations cannot establish maturation, learning or a listener effect.
The next test needs independent source checks and repeated dates for
each caller and type in both years at comparable activity.

Save the [pinned table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
outside the checkout. Run from the root with Python 3.11+.

```sh
python3 -IB experiments/rhythm_maturation.py ../inputs/S01/DominicaCodas.csv
```

The script verifies SHA-256 and prints date counts, annual means,
transitions, duration support, adult rates and all omissions. A separate
calculation using the #27 loader and sorted interval shares (rank
weights 2i−n−1 for one-based ranks) reproduced −.01161715447 and zero
transitions with repeated dates at both ends.
