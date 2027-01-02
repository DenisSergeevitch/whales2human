# Three chains still exceed the spacing cutoff after every disputed link is removed

[T-3603](../recheck-company-identity-conflicts/results.md) · [#3868](https://github.com/DenisSergeevitch/whales2human/pull/3868) · 2026-12-27 · @alitsvin with Codex · [Frozen plan](plan.md)

The [earlier audit](../recheck-company-identity-conflicts/results.md) prevented a chain from joining simultaneous tracks. Here we ask a different question. If one follows several accepted links, would the most distant pulse spacings still pass the original spacing test against each other?

**Three of 150 connected components fail even after removing both alternatives in every dispute.** All 378,307,260 repairs considered feasible in #3603 keep those 365 fixed links. Adding links cannot shrink a component's span. Consequently none of those repairs can also keep every chain strictly below 0.100 ms. That is an additional criterion. The earlier comparison of recorded appearances stands.

## Where the distinction matters

Each link joins an appearance in company to one recorded alone. The parent test used an absolute spacing difference below 0.100 ms alongside time and recording constraints. We preserve those links and check spacing alone across entire connected components. Counts exclude isolated vertices. A link inside a wide component need not be wrong.

| Graph | Links | Components ≥0.100 ms | Links in them | Largest span (ms) | Components ≥0.200 ms |
|---|---:|---:|---:|---:|---:|
| Original | 407 | 6 | 42 | 0.219 | 1 |
| Nearest | 386 | 3 | 14 | 0.172 | 0 |
| Best simultaneous-track repair | 386 | 3 | 14 | 0.172 | 0 |
| Fixed only | 365 | 3 | 8 | 0.140 | 0 |

The difference between the two tests is substantive. If two observations can each differ from an unknown common spacing by strictly less than 0.100 ms, a span below 0.200 ms suffices. The midpoint works. Every fixed component passes this weaker test. Neither tolerance is a validated limit on variation within an animal. Aspect, channel and peak measurement can change observed spacing. These counts do not estimate the number of whales or false identities.

## How many deletions are necessary?

[Path search](span.py) finds a path connecting the lowest and highest peaks in each violating component. Every valid solution must cut that path. Try each edge, solve the remaining components recursively and keep the smallest total. This leaves 362 of 365 links under the tight rule and all 365 under the wider one. [Independent verification](bound.md) finds three edge-disjoint paths and checks a feasible three-deletion solution.

- [Union-find recount](count.md) verifies all four graphs. Both reconstructions use the earlier loader and the same eleven previously analyzed groups.
- [Group and week checks](hold.md) locate the three cases in two groups and three recorder-weeks. Omitting one group leaves one to three violations. Omitting one week leaves two to three.
- [Precision check](round.md) found that each fixed link differed by at most 0.094 ms, yet the three chain spans were 0.110–0.140 ms. Allowing ±0.0005 ms per printed peak leaves all three violations intact. A post hoc enumeration in the independent verification found 18 minimum repairs across paths of lengths 2, 3 and 3. Spacing alone therefore cannot specify which links to discard.

The earlier simultaneous conflicts occurred in Georges 2022. The fixed span failures occur in groups 2023 and jordan2022. A useful next test would measure the spread of these peaks across repeated independent detections of the same known animal.

## Replay and credits

Use Git with both [parent revisions](../recheck-company-identity-conflicts/results.md#replay-and-credits) available locally, Python 3.11 and SciPy 1.17.1. From the repository root with assertions enabled, the following commands compare the [output](result.txt) and aggregate checks. The optimization script regenerates its tracked CSV.

```sh
set -eu
p=experiments/id-ipispan
python3 -IB "$p/span.py" | diff -u "$p/result.txt" -
python3 -IB "$p/count.py" | diff -u "$p/count.txt" -
python3 -IB "$p/hold.py" | diff -u "$p/hold.csv" -
python3 -IB "$p/bound.py"
git diff --exit-code -- "$p/bound.csv"
python3 -IB "$p/round.py" | diff -u "$p/round.txt" -
```

[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, mixed access terms. Reuse @abarsegov's derived tables, @SeiOkami's closest-link rule and @antonakulov's [loader](../recheck-company-identity-conflicts/analyze.py) and [repair IDs](../recheck-company-identity-conflicts/summary.json). The loader checks 22 files against the manifest via the replay scripts. Development group 2022 is read for checksums only. No raw recordings or source rows redistributed.
