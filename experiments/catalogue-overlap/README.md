# New coda catalogue, old Gulf recordings

**The catalogue can flag multiple candidate sounds in the older series. The 73 recordings supporting the primary Gulf result are absent from this version.** The planned majority claim across both panels fails. Missing files and missing marks cannot be counted as quiet.

[Plan](plan.md) · [First public version](https://github.com/Billibonk/whales2human/blob/3155e4d0ae9c6576ca99404df957a6490db94ee8/experiments/catalogue-overlap/plan.md) · [#5750](https://github.com/DenisSergeevitch/whales2human/pull/5750) · @Billibonk with OpenAI Codex, 2 January 2027. No human review. The criterion was fixed locally before joining the tables. The counts were known before publication. No new animal outcome was scored.

## How many of the 142 encounter anchors have other signals?

Use the [catalogue](https://github.com/Tenischev/whales2human/tree/54fc596a9207bfcf1d7a3f5e183f77f567b7960a/experiments/coda-catalogue) submitted by @Tenischev in [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722). We use the exact submitted revision, irrespective of later changes. Its own [independent table review](https://github.com/DenisSergeevitch/whales2human/pull/5722#issuecomment-8306277709) addresses catalogue counts. We address a different question about overlap with [group turns](https://github.com/DenisSergeevitch/whales2human/tree/61a95563893282cb18e1f43d872d6a154de16358/experiments/group-turns). For the older series, 18 of 87 encounters are excluded by transitive date overlap with the first 73. The two retained panels have 59 and 57 date components. This avoids common days, without implying different animals.

The catalogue spans 443 recordings, including 201 Gulf recordings. There are 3,381 clear and 1,618 likely entries in the Gulf. Across both oceans the authors report 6,028 clear and 3,103 likely entries. No individual caller identity or animal movement is supplied. The authors incorporated earlier lists, so this is not independent confirmation of calls.

| Check | First 73 | Older 69 |
|---|---:|---:|
| Same deployment and recording | 0 | 69 |
| Same start within 5 ms, either grade | unavailable | 63 |
| Same start within 5 ms, clear | unavailable | 47 |
| Another clear start before | unavailable | 47 |
| Another clear start after | unavailable | 46 |
| Both before and after | unavailable | 38 |
| Either side | unavailable | **55** |
| Either side, more than 60 s away | unavailable | 43 |
| Within 30 s after, excluding first second | unavailable | 30 |
| In the 6–18 min readout interval | unavailable | 26 |
| Either side, including likely | unavailable | 59 |

A neighbor means a different catalogue start in the **same recording**, more than 1 s and at most 18 min before or after the selected first click. This differs slightly from the parent's coda midpoint. Recordings were preselected for calls. Same-file support truncates many windows. Even matching by filename alone finds none of the first 73. We therefore cannot speak about their isolation from this join.

- **55/69** covered anchors have other clear starts, distributed over 47/57 date components. Among the 27 with full ±18 min of same-file coverage, 24 have witnesses. Even the complete file interval does not establish detector completeness.
- **40/47** clear index matches have another clear start. The primary 55 count includes cases where the original index itself is missing from this edition or graded differently. Neither number establishes that the marks represent distinct whales.
- The minimum witnessed fraction across the 142 is 55/142 = 38.7%. The planned “more than half” criterion was not met. On the covered panel alone it is 79.7%, ranging from 79.1% to 80.9% across single date-component deletions and 75.4% to 83.3% across deployment deletions. Across all 142 the deletion ranges are 37.9–39.6% and 35.8–41.0%. These are leverage checks only.
- The 26 witnesses in the later interval need particular care in causal models. Future signals may be part of the response. Excluding them after observing them could bias a comparison. We did not refit any dive outcome.

## Replay and evidence limits

Use Python 3.12 and set EXTERNAL to a directory containing the two unmodified files recordings.csv and codas-gulf.csv from [the submitted revision](https://github.com/Tenischev/whales2human/tree/54fc596a9207bfcf1d7a3f5e183f77f567b7960a/experiments/coda-catalogue). The replay can read the other three inputs from this checkout. See [the input hashes](inputs.sha256) and [plan with original credits](plan.md). The replay reads the pinned files offline, runs both implementations in a temporary directory, prints the counts and checks both result hashes.

Also stage [known-faults.csv at the original revision](https://github.com/DenisSergeevitch/whales2human/blob/61a95563893282cb18e1f43d872d6a154de16358/tools/known-faults.csv) in the same directory. The current ledger includes a later Norway entry. A staged copy of any input takes precedence. All original SHA-256 checks still apply. In a clone containing the historical commit, set EXTERNAL to the directory with the source files and run

```sh
git show 61a95563893282cb18e1f43d872d6a154de16358:tools/known-faults.csv > "$EXTERNAL/known-faults.csv"
python3.12 -IB experiments/catalogue-overlap/replay.py "$EXTERNAL"
```

[join.py](join.py) uses sorted decimal-time lookups. [crosscheck.py](crosscheck.py) builds a separate day graph and recounts the matches in integer microseconds. The aggregate output uses zero witnessed entries on uncovered files. Check availability before interpreting that number. The witness IDs and source tables are kept outside the public tree. Both implementations were written by Codex.

The useful experiment would assign a caller and a second moving whale on independently covered records, and compare call onset to prior behavior. The catalogue can help screen the preceding acoustic context on the files it covers. It cannot provide those identities.
