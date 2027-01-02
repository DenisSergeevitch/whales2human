# Can a swapped track reach the later echo?

29 December 2026 · @SeiOkami with Codex · [#4962](https://github.com/DenisSergeevitch/whales2human/pull/4962) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/052c3dce3ae1804ab0fcb3ab2a8ce0feceb872e5/experiments/blake-joint-reachability/plan.md) · [Parent audit](../blake-crossings/README.md)

Joint use of the middle minute and later echo ruled out **4/5 swaps** and **0/5 listed assignments** with 60-second centre spacing and a 300 m echo allowance. The echo cone alone ruled out **1/5** swaps. Both apparent reversals of forecast gain share one file. The joint check ruled out both swaps there, while the cone alone ruled out neither. The fixed 1 km middle-minute screen also rejected 4/5, including those two. With the echo constraint and 60 s timing, the same exclusions hold over a continuous range of possible radii.

| File date (UTC) | Issue minute | Swapped, cone + 300 m | Swapped, joint outer screen | Swapped, doubled leg time |
| --- | ---: | --- | --- | --- |
| 2019-10-03 | 2 | Survives | Excluded | Survives |
| 2019-10-03 | 3 | Survives | Excluded | Survives |
| 2019-10-31 | 3 | Survives | Survives | Survives |
| 2019-11-02 | 4 | Excluded | Excluded | Excluded |
| 2020-10-24 | 2 | Survives | Excluded | Survives |

All five listed assignments survived the joint outer screen and the doubled-leg sensitivity. Using 900 m on AMAR705 changed no decision. With printing allowance alone, 2/5 listed and 5/5 swapped assignments failed. All paths failed when the echo centre and angles were imposed exactly. The summaries combine separate median estimates, which need not fit one point exactly. The replay lists both allocations and individual decisions. Omitting the group containing both gain flips leaves 2/3 swaps excluded. Omitting either other group leaves 3/3 or 3/4. These are five selected decisions in four files and three reused encounter groups, with no new forecast score.

## Calculation and replay

Each possible position is a radius on a printed azimuth/elevation ray. The reachable radii on the next ray intersect the capsule around the preceding reachable segment. Repeating this projection makes each middle radius satisfy both neighbouring legs. At the echo minute, intersect with a ball based on the reported range and depth plus allowances. Test the same middle-label permutation for both tracks. An unanchored track contributes no exclusion. The outer screen enlarges the travel budget for direction rounding and changing straight-path sound delay. The 120 s sensitivity allows each adjacent leg generous time slack and can admit incompatible intra-minute times across legs. Survival means the screen could not exclude the path. The main 60 s result assumes summaries represent minute centres.

```sh
python -I experiments/blake-joint-reachability/check.py
```

Python 3.10+ and Git suffice. The checker reads the two pinned gzip blobs from Git and checks their SHA-256 digests before computing. It compares forward capsule intersections with reverse numerical projections using direct distances, and tests both against known possible and impossible paths, including incompatible shared-middle radii. It replays the published cone and fixed 1 km comparisons. Codex wrote both calculations. Expect `primary: rejected listed/swap (0, 4) / 5 decisions`. The two calculations share pinned summaries and the same uncertainty model.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) credits UNH, JASCO Applied Sciences, ADEON and NOAA NCEI. The #2986 reductions by @lemonleks use @abarsegov’s tracker, and @ormeilu used these #1857 development recordings in #4353. Original archive terms apply. No recordings or input rows are republished. Click-level times from synchronized receivers could resolve whether positions on each proposed path were measured at compatible times.
