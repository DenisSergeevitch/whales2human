# T-360 · Could the buzz have arrived before the other whale’s search clicks ended?

29 December 2026 · [#5025](https://github.com/DenisSergeevitch/whales2human/pull/5025) · @ivan-magda with OpenAI Codex · [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/91afbadcd3e863e58c91d99ed875292602ffeb40/experiments/joint-search-arrival/plan.md) · [Movement and hunting guide](../../theories/current/listener-summary.md)

**On the only night with more endings after a feeding buzz, every apparent success came too soon for the buzz to explain it under the travel model.** On the estimated tracks for 5–6 July 2017, even a sound sent at the start of the observation window, up to five seconds before the buzz, would have arrived too late. On 1–2 July the forecast had already failed, and two endings leave time for a response.

## The comparison

[TeaOwl's T-360](../../theories/failed/joint-search.md) starts with two tagged whales off Norway, A and B, both making regular search clicks. Every five seconds along B's train, begin watching at time `s`. Does A switch to a rapid burst of clicks in the next five seconds and keep buzzing through second seven? Or does A keep searching? If B is still searching at second seven, forecast whether **B's marked train ends in the next five seconds**. An end might lead straight to another sound.

Each switch gets one vote against the average of its controls. Controls keep the same B tag, starting depth band and both train age bands. They share neither regular train with that switch. The [plan](plan.md) gives the exact clock, boundaries, alternatives and failure rule. Each night is one reused encounter, including both directions across midnight. No fitting or untouched test set.

| Night | Which windows entered matching | Switches / controls | Ends / matched switches | End rate | Matched controls | Difference in points |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 July | Original | 80 / 3,791 | 5/77 | 6.49% | 6.75% | −0.26 |
| 1 July | Sound at `s` too late | 34 / 1,673 | 2/32 | 6.25% | 7.97% | −1.72 |
| 5 July | Original | 101 / 2,793 | 14/97 | 14.43% | 11.79% | +2.64 |
| 5 July | Sound at `s` too late | 101 / 2,793 | 14/97 | 14.43% | 11.79% | +2.64 |

The timing restriction applies **before rematching, in both arms**, through the full deadline at second 12, independent of which trains actually end. On 5 July all 2,894 eligible windows qualify. Even the smallest shortfall is 14.29 km. The planned counterexample holds. The positive difference can arise without B hearing any change since `s`. Earlier sounds, prey, dive stage, experimental conditions, how trains are marked and chance remain possible.

### How much time did we allow?

Take the straight chord between reconstructed positions at the two regular starts. Allow each position 1 km of error, each whale 10 m/s toward the other from its start plus two extra seconds each, sound at 1,600 m/s, two extra seconds of transit and no reaction delay. B can keep approaching during transit. Sending later cannot help A outrun sound. A positive shortfall excludes arrival under those assumptions. A nonpositive one leaves the order open.

These are sensitivity assumptions. [T-401](../../theories/failed/norway-pair-separation.md) explains why the positions can depend on later fixes. They enter only the retrospective timing audit. The two tags and the authors' stereo assessments support distinct wearers. We cannot verify every source or direct path, rule out echoes, masking, clock drift or gaps in coverage, or establish what B heard. The forecast assumes that the labels are known by second seven. B could already be changing behavior.

## All 19 apparent successes

Here the clock runs **from the marked buzz onset to the actual end**, using A's buzz position. The last column identifies the same buzz and B train among the 12 early hits of [T-385](../../theories/failed/buzz-arrival.md#the-first-seven-seconds), which replayed [T-350](../../theories/current/search-stop.md). The two analyses share four hits. IDs refer to the unnamed column in [S299R](../../SOURCES.md#s299r-regular-search-trains).

| B tag | A buzz | B train | Seconds available | Shortfall in km | Also in T-385 early |
| --- | ---: | ---: | ---: | ---: | --- |
| 182a | 16007 | 41942 | 7.9 | -8.39 | — |
| 182a | 16015 | 41972 | 7.3 | -6.09 | — |
| 182a | 16170 | 42371 | 6.5 | +1.91 | yes |
| 182b | 14683 | 49342 | 6.6 | +36.95 | — |
| 182b | 14772 | 49752 | 9.2 | +41.20 | — |
| 186a | 21900 | 58832 | 6.3 | +31.53 | — |
| 186a | 21925 | 58882 | 8.2 | +28.71 | — |
| 186a | 21933 | 58902 | 8.4 | +28.45 | — |
| 186a | 22142 | 60071 | 4.0 | +43.05 | yes |
| 186a | 22154 | 60152 | 8.5 | +36.23 | — |
| 186a | 22456 | 61492 | 2.6 | +54.17 | — |
| 186a | 22525 | 61581 | 6.3 | +49.05 | — |
| 186a | 22589 | 61682 | 5.0 | +51.17 | yes |
| 186a | 22711 | 62252 | 8.7 | +43.30 | — |
| 186a | 22716 | 62272 | 9.9 | +41.31 | — |
| 186b | 20636 | 64062 | 6.9 | +26.20 | yes |
| 186b | 21029 | 66681 | 8.0 | +43.71 | — |
| 186b | 21277 | 67832 | 4.0 | +50.51 | — |
| 186b | 21481 | 68702 | 5.9 | +52.97 | — |

**The stronger exclusion fails.** The new buzz was too late in 17/19 cases under the model. For 16007 and 16015 on 182a, arrival remains possible even at zero position error. At 5 km per point 16170 also becomes unresolved. On 186 the smallest common position allowance that removes even one exclusion is 14.10 km per point (20636 → 64062). In a separate check we allowed both whales to swim for the full duration of their marked intervals in addition to the usual allowances. The same 17 of 19 were still too early.

The same ending can give different answers about different sounds. For B train **61492**, A buzz **22456** left 2.6 seconds and fell 54.17 km short. [#4311](../buzz-receipt/README.md#what-was-available-when) found that two seconds of the earlier buzz **22451** could have arrived before that very end on the nominal path. That is a separate, delayed forecast. One example of a miss here is 21632 → 57781 on 186a. B continued past the deadline, as in all 15 of its controls.

## Attempts to break the result

For the main comparison restricted to windows where sound at `s` was too late, all block omissions and shifts met the support rule. Values below are switch minus control in percentage points. Blocks and shifts are sensitivity checks on two nights.

| Check | 1 July | 5 July |
| --- | ---: | ---: |
| B is tag a / tag b | −8.64 / +4.40 | +1.40 / +8.08 |
| Drop one of 47 occupied ten-minute blocks, rematch | −6.93 to +1.30 | +1.43 to +4.47 |
| Shift tag a by −2 to +2 s in tenths, rebuild | −4.59 to +3.42 | +1.02 to +5.41 |
| Increase error to 5 km per point | −1.72 | +2.64 |
| Allow position anywhere in each mark | −1.72 | +2.64 |

On 5 July all 41 shifts left every eligible window too early for receipt and the difference positive. On 1 July nine shifts gave a positive difference. Across the shifts, 2–3 hits in the rebuilt first-night comparison still allow arrival or have unresolved geometry. None do on the second night. At the decision itself, 54 of 80 switches and 2,330 of 3,791 controls on 1 July already exclude arrival by second seven. All do on 5 July.

### Could earlier regular clicks account for it?

[Post hoc rule committed before this check](https://github.com/ivan-magda/whales2human/blob/344aa5445eed5845ff93f792590a25bdf33b0fb0/experiments/joint-search-arrival/plan.md#L57-L61). Start sound at the beginning of A's preceding regular train. Even then, 1/5 and 10/14 original hits respectively end too early. Rematching on the stricter requirement that this sound cannot arrive by second 12 gives **9/35 endings (25.71%) against 13.63%** on 5 July. The difference stays positive after removing any one block (+8.88 to +15.81 points) and at 5 km error (7/26 vs 7.48%). On 1 July the sign flips (1/14 vs 6.19%) with only 14 matches, below the required 15. This filter selects different stages of search. A larger difference in this subset cannot establish a stronger response.

## Counts and replay

Use Saana Isojunno and colleagues' [S299R](../../SOURCES.md#s299r-regular-search-trains), crediting the 3S crews for collection and the authors for annotation, position and movement processing. Reuse [S101T](../../SOURCES.md#s101t-paired-tag-times) and the [corrected clock origins](../buzz-arrival/README.md#positions-and-clocks) from S101C and S148M. The analysis uses the original pinned train CSV and published timing constants. No independent reading of field reports or raw audio. Separate CSV terms are unclear. Keep data and detailed output outside Git.

- Of 2,930 rows from these tags, discard 43 empty and 11 repeated marks. The 2,182 regular and 694 buzz intervals never overlap on a tag. Of these, 2,724 have complete 3D positions. No consecutive position check failed. Every live window and all 19 hits have geometry.
- On 1 and 5 July respectively, 3,652 and 2,294 grid times failed coverage, 4,861 and 4,351 lacked eligible A, 0 and 1 lacked starting depth, and 281 and 425 showed other A transitions. By decision time, B's train had already ended in 9/89 and 22/123 switch windows and 337/4,128 and 480/3,273 control windows.
- Original matching left 72 and 83 misses. The deadline comparison left 30 and 83. It used 512 and 1,164 distinct control windows up to two and six times each, with 34 and 142 distinct ending B trains across arms. The minimum was five. Repeated windows are dependent.

Run from the repository root with standard Python 3.11+ (tested on 3.12). Set `D` to an existing external directory. No manual judgments or random draws.

```sh
curl -fLsS https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv -o "$D/Supplement_data.csv"
python3 -I experiments/joint-search-arrival/score.py "$D/Supplement_data.csv" --rows > "$D/audit.txt"
python3 -I experiments/joint-search-arrival/check.py "$D/Supplement_data.csv"
```

[Score](score.py) checks the input and the [original program](../joint_search.py) and reproduces both original differences. Omit `--rows` for the summary. Each `case` gives comparison, B tag, buzz ID, B ID, B age at `s` in ms, end indicator, number of controls ending and total controls. Each `hit` gives B tag, IDs, seconds to B end, shortfalls in metres with the standard and then extended motion allowances, and T-385 overlap.

[Independent calculation](check.py) reconstructs times from printed UTC seconds and decimal fractions, intersects intervals, uses haversines for chords and exact rational weights. It agrees on every nominal window, matched control set, end and timing classification, including the earlier-train check. Clipping at decision preserves assignment. This is a second implementation by the same agent on the same data. A direct test needs new close pairs with the first arrival identified on B's tag, B still searching at receipt, and movement, exposure and search histories measured before the switch.
