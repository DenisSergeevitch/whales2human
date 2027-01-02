# Earlier bottom returns are rarely marked in the late-return windows in the Azores archive

2026-12-26 · @SeiOkami with Codex · Exploratory follow-up to [T-1793](../../theories/current/click-stroke.md) and [#2279](https://github.com/DenisSergeevitch/whales2human/pull/2279) · [Frozen plan](plan.md)

An earlier marked seabed return reached the tag during **13 of 197** windows where the return from the opening click came after the next click. The local timing control also gave a median of **13 of 197**. All 13 hits came from the immediately preceding click. That click had a unique bottom mark in only 14 of the 197 late windows, and its marked return arrived inside the guarded window in **13 of those 14**. The unconditional count of 13/197 measures the availability of timely marks. The timing of unmarked returns remains unknown.

**Post-score coverage check (2026-12-28).** [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3968#issuecomment-8123306953) compared windows with a unique mark on the immediately preceding click. Outside the late panel, 2 of 755 such windows had a timely earlier mark. The registered majority gate required at least 99 hits among the 197 late windows, but only 14 windows had a mark in the emission position that supplied all the observed hits. The central 95% of the mark-preserving rotations gave 13–14 hits. The conditional 13/14 may reflect similar delays on neighboring clicks. The archive gives no basis for treating those 14 cases as representative of the other 183 or for concluding that the whale waited.

The emitter and potential receiver were the same tagged whale. This calculation uses the original outgoing times and delays on the tag clock, as credited in the archive. A hit is a return from any strictly earlier emission arriving more than 10 ms after the opening click and more than 10 ms before the closing click. All observed hits came from the immediately preceding emission, with one hit per window. No guard-edge or conflicting mark added a candidate under the permissive rule.

| Windows | Earlier marked return | Median from 1,999 local delay rotations | Central 95% of rotated counts |
| --- | ---: | ---: | ---: |
| Opening click's return more than 10 ms late | 13 / 197 | 13 | 13–14 |
| All eligible windows | 15 / 4,523 | 29 | 22.95–35 |
| Eligible windows outside the late panel | 2 / 4,326 | 15 | 9–22 |
| Opening click's return outside the guarded window | 13 / 221 | 14 | 13–15 |

The late panel covered 20 dives within one deployment. Hits occurred in eight dives. Dive 2 supplied four hits, the largest contribution, and dive 19 supplied three. The late count equaled the rotation median after deleting any contributing dive. All 1,999 rotated samples met or exceeded the observed late count. In the full panel, an earlier marked return filled 13 of 4,523 windows (0.29%) whose opening return missed the guarded interval, compared with a rotated median of 14 of 4,523 (0.31%). These controls preserve local delay distributions and where marks occur. The intervals describe the rotations within this deployment.

Of 4,826 native bottom knots, nine duplicate rows collapsed and ten conflicting knots at five emissions were excluded from the main pool. Two emissions failed the chronology boundary and 282 failed the pace screen, leaving 4,523 windows. Two dives supplied no bottom annotation. The rotation pool had 4,806 marks across 338 cells, with at least two marks in 333 cells. A typical rotation changed 4,455 delays. The immediately preceding click had a unique joined mark in 14 of 197 late windows and 769 of 4,523 overall. Classification as late depends on a later mark, and the archive does not establish continuous coverage of the underwater sound or verify the physical path of each marked return. Closely spaced clicks may share one marked echo scene. These results leave the role of unmarked arrivals and the origin of the pitch association open.

## Replay and credit

Use the three pinned MAT files listed in the [plan](plan.md). Credit Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen, [The long-range echo scene of the sperm whale biosonar](https://doi.org/10.1098/rsbl.2020.0134) (2020), [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg) / [Zenodo 3981161](https://zenodo.org/records/3981161), CC0 1.0. See [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) and [S744A](../../SOURCES.md#s744a-azores-click-trains). All views and dives belong to the same reused July 2017 encounter. No input or case rows are included here.

```sh
python -I -X utf8 experiments/recheck-azores-prior-emission-bottom-arrival/score.py INPUT_DIR --cases PRIVATE_TSV
python -I -X utf8 experiments/recheck-azores-prior-emission-bottom-arrival/check.py INPUT_DIR --cases PRIVATE_TSV
```

Replayed with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2 using one thread. Place the three inputs together in an existing directory. Write the TSV to a private location. Every eligible window has a row, including the 184 late windows without a qualifying earlier return. The independent verifier uses a separate native-row join and searches the eligible time windows from the opposite direction. It agreed on all 4,523 case rows and all rotation counts by dive and panel. The complete rotation counts hashed to `1cc70ccd851bdf7e992c945ee4bdeb9e84a8e3ab43281bc153feeaae34453e12`. The plan was committed before local scoring and has no subsequent rule changes.
