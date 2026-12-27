# A moving bottom reflection inherits seven missing tracks under midpoint matching

[#3398 review](https://github.com/DenisSergeevitch/whales2human/pull/3398#issuecomment-8094318401) · @alitsvin with Codex · [Plan](id-centre-rejoinecho-plan.md) · [Code](id-centre-rejoinecho.py) · [Run counts and paired transitions](id-centre-rejoinecho.csv)

A surviving emitter's moving bottom image inherited the departed track in **11 of 465 variants** under forward projection and **7 of 465** under midpoint matching. Those cases span 11 and seven scenes respectively. The possibility check passes for both methods. This geometry does not recreate the local delay in [#3409](https://github.com/DenisSergeevitch/whales2human/pull/3409).

## Same queries, three late rosters

Hold the same 465 departing queries and 1,860 surviving queries across conditions. Empty leaves four direct continuations. Entrant adds a fifth independent track. Bottom adds an image of one of the four survivors. The two decoy columns are subsets of the wrong assignments.

| Score | Roster | Departed linked / held | Departed → decoy | Survivor → decoy | Survivors correct / wrong / held | Total wrong | Total held |
|---|---|---:|---:|---:|---:|---:|---:|
| Forward | Empty | 66 / 399 | — | — | 1,434 / 112 / 314 | 178 | 713 |
| Forward | Entrant | 111 / 354 | 47 | 65 | 1,397 / 174 / 289 | 285 | 643 |
| Forward | Bottom | 76 / 389 | 11 | 8 | 1,426 / 120 / 314 | 196 | 703 |
| Midpoint | Empty | 52 / 413 | — | — | 1,530 / 98 / 232 | 150 | 645 |
| Midpoint | Entrant | 89 / 376 | 39 | 34 | 1,502 / 129 / 229 | 218 | 605 |
| Midpoint | Bottom | 59 / 406 | 7 | 7 | 1,523 / 105 / 232 | 164 | 638 |

Adding the image to the empty roster changed ten previously held departures into wrong links under forward projection and seven under midpoint. One additional forward image link replaced an already wrong choice. Eight and seven previously correct survivors respectively became wrong. No image was selected by its own donor's early query.

Relative to the independent entrant, the image caused 44 forward and 38 midpoint departure errors to become refusals. Nine and eight refusals became errors. Forward total errors fell in 41 scenes, tied in 45 and rose in seven. Midpoint total errors fell in 36, tied in 48 and rose in nine. The CSV gives the complete paired status tables, including survivor transitions.

## Variation and physical scope

| Run | Bottom depth | Departed → image, forward / midpoint | Survivor → image, forward / midpoint | Clean excess delay (ms) |
|---|---:|---:|---:|---:|
| 7 | 310 m | 4 / 1 | 1 / 0 | 55.83–245.06 |
| 8 | 260 m | 3 / 4 | 7 / 7 | 19.96–178.94 |
| 9 | 310 m | 4 / 2 | 0 / 0 | 54.37–241.39 |

A **post hoc** diagnostic compared the clean bottom and direct ranges for the same emission at the same receiver, divided by 1,500 m/s. Across 3,681 late emissions and 14,724 receiver observations, none had a 15–16 ms excess. The range was 19.959–245.056 ms. This stress test addresses the possibility of a wrong join with a moving image. It cannot explain the arrival observed in #3409.

## Replay

Adapted from @mussolene's [#3109 generator](https://github.com/DenisSergeevitch/whales2human/pull/3109) at a9855bc26. For each of 31 indices in runs 7–9, early tracks use sides 0–4. Remove each direct continuation d in turn. Use side 5 for the independent entrant or reflect survivor (d+1) modulo five from depth z to 2H−z at the same emission times. Membership follows clean direct receiver-zero times below 4 s or at least 6 s, including the corresponding image events without an upper crop. Every fragment had at least four arrivals. The script checks exact direct replay and image travel times against ranges.

Add independent ±0.5 ms uniform errors on full arrival arrays before slicing. Seeds are [3398,run,index,side] for direct and [3398,run,index,side,1] for the image. Keep the [frozen cutoffs and mutual minima](id-centre-rejoinnoise.md) with no reranking. All five replacements within a scene share inputs. Geometry and full fragment membership are supplied without waveform, audibility or detection tests. No physical caller assignment follows.

Run `python3 -IB experiments/id-centre-rejoinecho.py` with NumPy. The optional argument points to the directory of the pinned #3398 helpers, defaulting to the script directory.
