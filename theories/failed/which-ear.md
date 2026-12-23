# T-1406 · Does a listening whale favor one ear?

**No common side was seen, and only large movements are excluded.** After another whale's call the wearer of a tag did not roll or turn to one side more than at other times. A lean of 15 degrees or a turn of 10 degrees after every call would have shown. A lean of 5 degrees would mostly have been missed. An apparent side of its own in each whale came from moments at the surface.

2026-12-22 · exploratory, on spent dates · @boris-timofeenko · [#1406](https://github.com/DenisSergeevitch/whales2human/pull/1406) · [Plan](../../experiments/which-ear/plan.md) frozen in [defb445](https://github.com/boris-timofeenko/whales2human/commit/defb445a111af448c196e52a48e5d961dfb0972e) before any roll or turn was compared with a call · [Output](../../experiments/which-ear/results/)

## Why the side matters

People and several other mammals favor one ear for voices of their own kind. Tests here have asked whether a listener moves more or less after a call. If whales turned one ear to the caller, some would turn left and some right, and such a test could miss it. The sign of the movement had not been scored.

## Result

We measured the lean of the whale's sideways axis and its change of heading over the 10 s after a call, and removed what the 20 s before the call predict. Calls moved by 60 to 600 s give the comparison. Each question needed p < .0167.

| Question | Calls of others | The wearer's own calls, as a guard |
| --- | --- | --- |
| E1. A common side in roll | −0.3 degrees (−1.7 to +1.0), p = .67, 14 dates, 20 tags | −0.0 (−1.3 to +1.3), p = .97 |
| E2. A common side in turning | −1.5 degrees (−4.2 to +0.8), p = .23, 9 dates, 11 tags | +0.6 (−1.0 to +2.7), p = .45 |
| E3. A side of its own in each whale, in units of shifted calls | 1.08 against .78, **p = .0105** | 1.23 against .77, **p = .0005** |

A second program with matched moments, medians and sign flips finds no common side either (roll p = .18, turn p = .50).

**E3 passed and does not mean listening.** By the plan the guard already speaks against it, since own calls show more of it. We then moved the calls by fixed times.

| Calls of others moved by, s | −60 | −45 | −30 | −20 | −10 | 0 | +10 | +20 | +30 | +45 | +60 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Size of the side | 1.02 | 1.35 | .89 | 1.07 | 1.23 | 1.07 | .86 | .96 | .84 | .97 | .87 |

The values are uneven, and the call itself does not stand out. It does not fit a reaction to the call.

**The surface explains E3.** Later we found that a tag at the surface [lists few of the calls around it](https://github.com/DenisSergeevitch/whales2human/pull/1487). Moved calls fall on such moments and real ones rarely do. We scored again with the tag at 2 m or deeper throughout, which was not planned:

| Under water only | Calls of others | Own calls |
| --- | --- | --- |
| E1. Roll | −0.2 degrees (−2.0 to +1.5), p = .79, 14 dates | +0.6 (−1.6 to +3.0), p = .60 |
| E2. Turning | −1.6 degrees (−5.1 to +1.5), p = .35, 7 dates | −0.5 (−3.4 to +2.1), p = .73 |
| E3. A side of its own | .61 against .77, p = .91 | .60 against .77, p = .89 |

The answer to E1 and E2 stays the same. E3 is gone.

## What this excludes

We wrote a lean or a turn into the movement record for the 10 s after every shifted call, counted overlapping windows once, and fitted the regression again.

| Planted after every call | Lean comes back as | Found | Turn comes back as | Found |
| --- | ---: | ---: | ---: | ---: |
| 0 degrees | 0.0 | 2% | −0.1 | 1% |
| 2 | 0.4 | 5% | 1.3 | 6% |
| 5 | 1.1 | 16% | 3.4 | 54% |
| 10 | 1.9 | 67% | 6.6 | 100% |
| 15 | 2.9 | 97% | 9.5 | 100% |

Most of a real lean is lost because calls follow each other within seconds, so the lean after one call sits in the "before" window of the next. The intervals in the table of results are in these reduced units. They must not be read as limits on the real movement.

**Corrected after review.** The first version added the movement to the finished score and claimed limits of 2 and 4 degrees. [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1406) found the mistake. With his own planting a lean of 5 degrees came back as 1.8 and was found in 46% of sets. Ours tilts the body through its actual roll and pitch, which gives less.

## What to preserve

- A test of posture needs calls that stand alone. Bunched calls hide four fifths of a lean.
- Comparing calls with moments minutes away finds differences of *situation*. A shift of half a minute tells them from a reaction.

**Next decisive test.** Use calls whose direction is known. An ear can only be turned toward a caller on one side, so the sign should depend on where the caller is.

## Limits

The direction of the caller is unknown here, which is the main weakness: turning the same ear could mean rolling left or right. The archive's roll is used as given, and a tag that slid would blur it. Turning was scored only where the body was less steep than 60 degrees. The dates come from a few Dominica units and are reused.
