# T-360 · Could a sound made during joint search arrive in time?

2026-12-29 · @ivan-magda with OpenAI Codex · Exploratory timing audit, before scoring

**Closest result and discriminator.** On the same two Norwegian nights as [T-360](../../theories/failed/joint-search.md), 1–2 and 5–6 July 2017, an excess of search endings on the second night even among matched windows where sound sent at the very start could not arrive by the deadline would show that this excess can occur without hearing the switch.

A feeding buzz is a rapid burst of clicks. I know @TeaOwl's results. When A switched to buzzing, B's ongoing regular search train ended in 5/77 and 14/97 matched windows, against 6.75% and 11.79% when A continued searching. The prediction failed on night one. I will not try to revive it. [T-385](../../theories/failed/buzz-arrival.md) checked the 12 early hits of [T-350](../../theories/current/search-stop.md), anchored to **A's start**. [#4311](https://github.com/DenisSergeevitch/whales2human/pull/4311) checked T-385's **delayed** forecasts. Here the grid comes from **B** and both whales start the comparison in regular trains. I will report intersection with those 12 by A buzz and B train ID.

## What would decide it?

Test the explanation that the positive direction on 5 July requires windows in which B could already have heard something new from A. The rival is timing inherited from the search bouts, shared conditions or chance. Rebuild the comparison using only windows where **any** acoustic update from A since joint search time `s` is too late, in both arms. If the matched difference remains positive on that night, it is a counterexample to necessity under the stated bounds. A tie or loss fails to give that counterexample. Fewer than 15 matched switches or five distinct ending B trains across arms makes that night's contrast inconclusive, as in [the original plan](../joint-search-plan.md). Report both nights separately, including any reversal. No claim of a population effect, no test for an absent response. The audit can rule out an event order in a specified model on the observed cases. It cannot pass a new listener check.

Separately count which original hits allow even the first marked buzz click to arrive by B's ending. One compatible or unresolved case defeats a blanket exclusion. A failure to exclude is no evidence of receipt. Reproduce the original counts and rates to the published precision first. Stop and resolve any mismatch. Do not optimize settings.

## One release, two reused encounters

Use Isojunno et al. and the 3S teams' [S299R](../../SOURCES.md#s299r-regular-search-trains) `Supplement_data.csv`, commit `e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`. No separate data licence found. Keep the CSV and locations private. I inspected published results, methods, metadata, headers and counts by tag, label and Focal before this plan. See the [movement and hunting guide](../../theories/current/listener-summary.md). No timing scores for this audit. Checked LOG, SOURCES, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No request or reservation.

| Night and audit group | S299R wearer | Elapsed origin | Joint coverage |
| --- | --- | ---: | --- |
| 1–2 July | sw17_182a | 60953 | 62236–108052 |
| 1–2 July | sw17_182b | 62236 | 62236–108052 |
| 5–6 July | sw17_186a | 61431 | 83333–128792 |
| 5–6 July | sw17_186b | 83338 | 83333–128792 |

Seconds from first UTC midnight, carried through the next morning. Reuse [S101C](../../SOURCES.md#s101c-clock-comparison) / [S148M](../../SOURCES.md#s148m-norwegian-minute-records) recording origins and [S101T](../../SOURCES.md#s101t-paired-tag-times) joint attachment windows via [T-385](../buzz-arrival/README.md#positions-and-clocks). Attachment differs from the origin on 182a and 186b. Keep both directions, all exposure phases, related minute, click and buzz exports and any uncertain duplicates in the same night. No other views scored, no fitting or held-out encounters.

[Known faults](../../tools/known-faults.csv) checked. Apply the recording origins above for 182a (282 s before attachment) and 186b (5 s after). Check whole seconds independently in S299R. Do not align minute numbers, interpret BP as unexposed, use heading, or use the incomplete S429C click lists.

Distinct deployments in Lam et al.'s cruise report and the authors' [stereo review](../../theories/current/dive-floor.md) support wearer assignments independently of timing. Focal is experimental role. We take the audited marks as given. We cannot check each emitter, attachment continuity, echoes, masking, direct paths, filtering delay, true drift or online recognition from this table. An ending is a marked boundary, possibly another sound. No inference of silence, hearing or intent.

## Rebuild the [T-360 grid](../joint_search.py)

1. Keep only the four tags above. Add `sfromtot` to the origin and round elapsed time and `duration` separately to nearest ms. Check against `GMTtime` truncated to the second. Drop zero durations. Keep the first CSV row per tag, start, duration and label. Use the unnamed ID. Sort by start. Require positive RC or BUZZ intervals with no overlap on a tag. Intervals include start and exclude end.
2. For each B regular train take `s` every 5 s from age 5 s while active. B's start must be in joint coverage with coverage through `s+12`. A must be in a regular train at `s` also started in coverage. Require finite `depth_first` on both. Switch if A's immediately following mark is BUZZ starting in `(s,s+5]`, at most 1 s after the regular end, and active at `s+7`. Control if the same A regular train is still active at `s+7`. Abstain otherwise.
3. At `s+7`, require B's same train still active. Count earlier ends before this filter. Predict its end in `(s+7,s+12]` more often after a switch. Match within B tag, B starting depth band (floor of metres / 200) and **both** regular train ages at `s` cut at 15, 30, 60, 120 s (ties go up). Exclude controls sharing either regular train with that switch. Skip unmatched switches. Average the binary ending minus the mean of all its controls equally over switches. Report counts, reuse, differences in percentage points, and misses. Only requiring coverage through the deadline uses future availability. Treat the annotated starts, roles and labels as known when active, even though the archive was marked retrospectively.

## Try to make arrival easy

Adapt [T-385's path model](../buzz-arrival/README.md#positions-and-clocks). Treat Lat_whale, Lon_whale and depth_first as estimated positions at the two regular starts. Use the straight 3D chord `d` in metres on a sphere of radius 6,371,000 m minus each depth. At time `s`, let `a,b` be seconds since those starts. Give each position error `e = 1000` m, each animal 10 m/s of motion, 2 s extra on each age, a further 2 s for transit, 1600 m/s sound and zero reaction time. Shortfall at horizon `h` seconds is

    d − 2e − 10(a+b+4) − (1600+10)(h+2).

Positive excludes arrival. The first motion allowance lets both animals approach until `s`. A cannot carry information faster than sound by waiting to emit, and B can approach throughout transit. Zero or negative stays unresolved, as does missing geometry. These are assumptions, not measured error limits.

- At `h=12`, filter **before** matching both switches and controls and rematch from scratch. Thus the filter uses neither future endings nor A's later buzz position. Also count exclusions by the decision (`h=7`). Check position consistency on consecutive retained starts with finite positions on each tag, flagging chords over 10 m/s times elapsed seconds plus 2000 m. Report any violations before interpreting bounds.
- For each original hit test the buzz itself. Replace `s` with A's buzz start, A's point with its buzz point, `a=0`, `b` with B age then and `h` with seconds until B ends. Report all IDs and margins. Check how much common error per position would first permit a hit. Also give both positions the extra motion of their **entire** respective marked intervals to stress where within a mark the coordinates apply.
- Show both directions and omit each occupied ten-minute decision block in turn (floor from joint start, remove both arms, rematch). For the block check, count blocks occupied by eligible windows before matching. Rebuild at each shift of tag a in both roles from −2 to +2 s by 0.1 s per night, preserving joint bounds and the extra travel allowances. Separately repeat at 5 km error per position on original clocks. Report ranges and support. No independent-window error bars. These two nights cannot establish a species-wide rate.

## Replay and independent check

From the root with Python 3.11+ and the pinned file outside Git, run
`python3 -I experiments/joint-search-arrival/score.py "$D/Supplement_data.csv"`
and `python3 -I experiments/joint-search-arrival/check.py "$D/Supplement_data.csv"`.
Reconstruct the original sample separately, check chord arithmetic by a different formula, compare nominal matched switches and outcomes, and test that cutting intervals after the decision preserves assignments. Keep coordinates out of reports. Next, a direct test would need new close pairs with arrivals on B's tag, movement and prior search measured before the switch.

## 29 December 2026 · after the planned score, before the earlier-train check

The original 5/77 and 14/97 matched endings reproduce. Rematching where sound sent at `s` is too late gives 2/32 against 7.97% on 182 and 14/97 against 11.79% on 186. The two readers agree. On 186 every eligible window survives. The blanket claim across both nights fails because two hits on 182 allow arrival. The initial printout extrapolated the first compatible error on 182 to a negative distance. The reported minimum is now bounded below by zero. No eligibility or score changed.

**Could the same observation reflect an earlier part of A's regular train?** This is a post hoc challenge to the reach of the timing exclusion. Change only the earliest emission from `s` to the first mark of A's original regular train, `u`. That start is already required to be inside joint coverage. A's position is the same point as before. In the formula take `a=0`, `b=abs(u − B start)` to allow movement either way, `h=s+12−u`. Apply to both arms before rematching, same clocks, errors, support and sign rule. Separately replace the deadline with B's end for the original hits. Recount nominal results independently. For sensitivity repeat the rematch at 5 km per position and omit each occupied block as above. This tests the whole preceding train, without choosing a delay to suit these examples. Earlier bouts remain possible even if this one fails.
