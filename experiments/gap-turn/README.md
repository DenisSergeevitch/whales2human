# Replay orientation at ten click gaps

[T-1635 follow-up](../../theories/failed/gap-turn.md) · [#5854](https://github.com/DenisSergeevitch/whales2human/pull/5854) · [Public plan before measuring the angles](https://github.com/maximlafe/whales2human/blob/17fc7fa3adde6359e4e060e5530bedb2673f1841/experiments/gap-turn/PLAN.md) · [Later plan before projecting on a forward axis](https://github.com/maximlafe/whales2human/blob/2432eb3188fe4017839ed4e5934d7cebc159e310/experiments/gap-turn/ROLL.md)

## Data and credit

Use the [#3699 inputs and clocks](../pause-follow-through/plan.md#reconstruct-before-extending) for the [original pressure question](../../theories/failed/pause-follow-through.md). All records are reused. The two short rises were known. The separate 2018 hydrophone array in S06 cannot confirm these 2014–15 events.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Tiago A. Marques, [cue-rate supplement, revision f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd), 2024. Credit the field and annotation teams including the Dominica Sperm Whale Project. Save the original Related Files `clall.txt` privately, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Local analysis, redistribution terms unclear. Use the tag field and times, discarding exact repeats. [T-2438](../click-gaps/README.md#what-the-missing-dives-do-to-merged-results) documents two missing 119b dives.
- [S06](../../SOURCES.md#s06-depth-and-posture). Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [Mendeley Data v2](https://data.mendeley.com/datasets/msvscjgtfp/2), 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use original 10 Hz pressure and tag-frame M and A. Save eight files with names of the form `sw14_119aprh10.mat` under `S06/`. Use sw14_119a/b, sw15_061b/c, sw15_078a/b, sw15_090a/b. [SHA-256 manifest](../behaviour-labels/inputs.sha256). Exclude pressure faults with #3699's margins. No repair of the published posture or use of processed angles in the primary forecast.
- [S1821W](../../SOURCES.md#s1821w-wear-estimates), @yesetsissenov, [#1632](../behaviour-labels/README.md). The inherited [reader](../pause-follow-through/score.py) verifies the wear estimates, marks and sensor files. Use the [bouts](../behaviour-labels/bouts.csv) only in retrospective diagnostics. [S3858N](../../SOURCES.md#s3858n-forward-axes-in-tag-coordinates), @sergey-nechaev, [#2647](../../discoveries/drifting-posture.md). Reuse [stays.csv](../nose-axis/stays.csv) for the roll check only. Derived from S06. Both repository tables are hash checked. Credit @abarsegov for the [sign error](../../discoveries/compass-repair.md) and @SeiOkami for [testing combined repairs](../compass-stay-turns/README.md).

## Commands

From the repository root, Bash, Python 3.12.3, NumPy 2.6.0 and SciPy 1.17.1. Set the directory containing `clall.txt` and `S06/`. Use the original release files, without an S06 wrapper. No network access or manual tagging needed during replay. All diffs should be empty.

```bash
set -eo pipefail
data="../inputs"
d=experiments/gap-turn
old=experiments/pause-follow-through
python3 -I -B "$old/score.py" "$data" | diff -u "$old/score.txt" -
python3 -I -B "$old/check.py" "$data" | diff -u "$old/check.txt" -
for p in angles timing roll context selection verify
do
    python3 -I -B "$d/$p.py" "$data" | diff -u "$d/$p.txt" -
done
```

## Reading the transcripts

- [angles](angles.txt) reproduces the four original counts per date and adds the screens in [PLAN.md](PLAN.md). The history, motion and marks exclusions precede the original sample. Then come buffer, missing dives, sparse A and sensor exclusions. Ungraded rows are subsets of the final warning and control counts. Match without using outcomes, requiring complete control coverage. A reused minute carries the same tag and tick. The last distance is the squared scaled distance to the fifth reference. No refit on the test date. Deletions rematch.
- [timing](timing.txt) uses the last A mark before issue, even if the mark itself is uncertain. Role A is the recorder with the gap. M and A columns denote magnetic and acceleration sensors. Angles in degrees, times in seconds. First crossing is the end of the first five-second mean reaching 20° relative to the last-mark mean. Early is strictly before 30 s, late has a preceding sample at or after 30 s, edge straddles the boundary or reaches it exactly. A shorter final step to issue is allowed. Projecting the same mark ±3 s on B differs from reselecting all rows on changed clocks in the primary sensitivity. The all-control comparison was added after the score.
- [roll](roll.txt) implements [ROLL.md](ROLL.md). Columns show bounds before subtracting twice the assumed error, then aggregate counts at four error levels. Keep the smaller result across two signs for 119b. Full-record axes never enter the forecast. A change could reflect tag slip or local field error. [context](context.txt) additionally splits B's post-issue bounds by the retrospective 20 m rise in 60 s. Of 1,264 scored control windows one lacks buffered 60 s coverage.
- [selection](selection.txt) changes the warning and reference groups separately after seeing a sign reversal on `ok` bouts. Retrospective selection requires both tags labeled `ok` from −180 to +30 s. The first history-only attempt used the last 60 complete shallow seconds below 1.5 m since the preceding deep excursion, with median acceleration within 15° of tag z. This failed as a mounting check. Tag z can point away from vertical even at rest. The follow-up instead compares successive such medians before issue, separated by an excursion below the 200 m depth line. A change ≤15° on both tags qualifies. Both measures can reflect movement at the surface. Neither guarantees stable placement during a dive.
- [verify](verify.txt) checks all ten warning identities against the earlier recount. Starting from the same eligible rows, dive starts and input arrays it recomputes sensor changes with cross products and dot products, rebuilds distances, chooses one neighbor per dive before ranking, checks all 50 assignments and both primary errors. It also checks all 50 warning projections and the pre-mark and waiting-period angle maxima by a second calculation. Same analyst. No biological replication.
