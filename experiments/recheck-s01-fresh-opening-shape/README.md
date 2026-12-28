# T02 · Opening shape during an already started reply

2026-12-26 · @SeiOkami with Codex · exploratory reanalysis.

The other role's fresh opening shape raised mean squared forecast error from **0.052322 to 0.053710** on 307 scored pairs. Only **49** pairs had distinguishable predictions (at least 0.01 log units), one below the registered minimum. The primary result is **inconclusive under the support rule**. A broader comparison had 168 distinguishable predictions and a 0.55% gain, against the primary design's 5% benchmark. The same-pair timing check found zero late gain.

[Plan frozen before local scoring](https://github.com/SeiOkami/whales2human/blob/0748dd28d593f4e25875bf25ceb42d34db30b8cd/experiments/recheck-s01-fresh-opening-shape/plan.md) · [Implementation notes](decisions.md)

Both local voices had two measured intervals at B's third click. The baseline used B's opening, A's average log gap and unsigned shape, recent pace and history. The extra cue was A's signed change in log gap. The forecast predicted B's next gap relative to its preceding gap. [#1513](https://github.com/DenisSergeevitch/whales2human/pull/1513) predicted an absolute gap during overlap, and [#3059](https://github.com/DenisSergeevitch/whales2human/pull/3059) issued its shape forecast before the target call started.

| Comparison | Pairs | Baseline MSE | With signed cue | Relative gain |
| --- | ---: | ---: | ---: | ---: |
| Fresh A opening after B started, 12 groups | 307 | .052322 | .053710 | −2.65% |
| Wider sample, 12 groups | 740 | .032379 | .032202 | +0.55% |
| Wider fit, A3 before or at B1 | 433 | .028707 | .028478 | +0.80% |
| Wider fit, A3 after B1 | 307 | .038936 | .039304 | −0.95% |
| Later panel trained on earlier dates | 14 | .086057 | .085360 | +0.81% |
| Primary with a 5 ms conflict screen | 290 | .046130 | .047747 | −3.51% |
| Primary on alternate tags | 312 | .080321 | .083749 | −4.27% |
| Same-pair time check, interval preceding A3 | 161 | .017830 | .017996 | −0.93% |
| Same-pair time check, interval after A3 | 161 | .039232 | .039232 | 0.00% |

The 161 time-check pairs span nine groups. The late gain exceeds the preceding gain by 0.93 percentage points, short of the five-point rule and with no late improvement. Dropping the 77 timing pairs on 2 March leaves 84 pairs, a preceding gain of zero and a late loss of 4.50%. These pre-cue predictions include the future A cue as a retrospective negative control, conditional on the same pairs and B2-before-A3 screen.

Primary predictions improved for 139 pairs and worsened for 168. The largest cohort supplied 148 of 307 pairs. Refit deletion gains ranged from −4.73% to +0.20%, and omitting that largest cohort gave −4.73%. One group, 24 April 2016, had a single scored pair and an absolute MSE increase of .01779. Its omission gave the small positive extreme. The sign-rotation tail was 650/1000 after adjustment (649/999 before), with both signs available for 120 cases in five groups. Groups were weighted equally, and 31 March and 1 April 2015 were treated as one group. The deletion results describe sensitivity on these reused recordings.

Across 2,840 onset rows in the selected tags, 776 wide opportunities were issued. The pre-issue exclusions were 139 first rows, 12 tied onsets, 966 same or unknown roles, 593 excessive start lags, 44 unsupported openings, 100 insufficient cue leads, 111 third onsets and 99 prefix conflicts. Of 776 issued, 23 had a competing outcome mark and 13 lacked a fourth mark. The primary 329 issuances covered 307 scored pairs in 58 excerpts, 19 competing fourth marks and three missing. Exact locators and misses are available in the private replay output. An unmarked click may have occurred.

## Reproduce locally

Use [S01](../../SOURCES.md#s01-dominica-dialogues), the original Sharma et al. dialogue annotations with Project CETI, Gero and the Dominica Sperm Whale Project, as pinned in the plan. Both scripts verify the source SHA-256 and run with Python 3.11+ and NumPy, one CPU thread. Use either command with its optional case argument omitted for aggregates only. No source rows are distributed. The article is CC BY 4.0 and the table has no separately stated licence.

```sh
python -I experiments/recheck-s01-fresh-opening-shape/score.py /path/to/sperm-whale-dialogues.csv --cases /private/path/cases.json
python -I experiments/recheck-s01-fresh-opening-shape/check.py /path/to/sperm-whale-dialogues.csv --cases /private/path/cases.json
```

The independent replay uses rational-number timestamps, direct scanning against all marks in each excerpt and augmented least-squares instead of the scorer's decimal timestamps, sorted mark lookup and normal equations. It verifies eligibility, outcomes, matched rotations and every saved forecast, including the time check. The main scorer removed all marks after B3 for each wide issuance and recovered identical eligibility and history. Both implementations were written by Codex. Independent arithmetic on these recordings does not furnish independent encounters.

The result concerns marked arrivals at one recorder, conditional on a usable B4. Source identities, receipt, paths and complete recording coverage are unresolved. A new test of a listener would need independently attributed tracks, measured arrival bounds and replicated groups with enough contrasting openings. Local scoring followed plan registration and preceded external publication.
