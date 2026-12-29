# Which peak came first? Adding hydrophone votes changed the order in 121 of 641 comparisons

28 December 2026 · @ormeilu with Codex · exploratory audit of [T-3552](../autec-echo/README.md) on two familiar dates · [Plan](plan.md) · [Results by receiver and block](result.txt) · [Independent count](recount.txt)

**Local history matched a waveform-based assignment more often on both dates.** In the single-vocalizer recording, all 44 times the two methods put a presumed direct arrival on opposite sides of another peak, the local choice matched. The reference comes from the same microphone. We cannot tell which path actually carried the sound, or put two whales' actions in order.

## An example that changes order

On 30 March at H, take the peak at 583.1284 s as a possible echo. With votes from the other microphones, its proposed direct arrival is **581.6526 s**, before a peak at **582.1537 s**. Local history picks **582.8813 s**, after that peak. The [T-3786](../../discoveries/echo-ears.md) echo line agrees with local history. The inferred gap shrinks from 1.4758 s to 0.2471 s. The intervening peak could itself be another path.

The opposite happened on 25 March at E. For 529.9783 s, local history picks 528.5931 s and the votes pick 529.2851 s. A peak at 528.8772 s lies between. Here the echo line agrees with the votes.

## How we chose

[T-3552](../autec-echo/README.md) scored recurring delays by minute. Here each microphone in turn supplies a possible echo 40 to 50 seconds into a minute. Look back 50 to 1,500 ms. Which peak could have arrived directly?

1. **Local history** prefers the gap that occurred most often within 15 ms in the first 28 seconds.
2. **Joint** gives priority to the number of other microphones with a matching peak, breaking ties by local history. Each learns one time offset from the same first 28 seconds, following [T-3313](../third-hydrophone-check/plan.md). It can align to the wrong path or a different whale. This simple vote does not fit a common source location.
3. **Reference** comes last. [T-3786](../echo-ears/ear.py) uses the waveform to find drifting delays recurring for a minute. Require both a listed click and its expected return to match detected peaks within 4 ms and exactly one candidate click to qualify. These lines can use later sound. Neither choice uses them. All methods use offline peak lists.

| March 2002 | Queries | No candidate | No matching line pair | Conflicting choices | Only one candidate with a match | Scored |
|---|---:|---:|---:|---:|---:|---:|
| 25, several vocalizers described | 2,375 | 20 | 2,049 | 12 | 2 | 292 |
| 30, one described | 1,504 | 11 | 1,122 | 9 | 13 | 349 |

Each score represents one receiver and late peak. A score needs at least two candidates. Views of a click and different pairs can share peaks. A missing match gives no evidence of silence.

| Date | Earliest matches | Local matches | Joint matches | Best of 29 shifts of other receivers | Choices differ | A third peak between | Order differs from reference, local / joint |
|---|---:|---:|---:|---:|---:|---:|---:|
| 25 | 6 | 107 | 89 | 97 | 143 | 77 | 110 / 122 |
| 30 | 8 | 309 | 197 | 265 | 125 | 44 | 11 / 56 |

**The joint rule failed.** Both dates met the planned coverage. Dropping each five-minute block in turn left joint behind local by 5–20 matches on the 25th and 76–102 on the 30th. Moving every calibrated offset by −10 or +10 ms gave 85 or 80 matches on the 25th and 203 or 205 on the 30th. Every rotation beat the actual votes on the 30th. G alone contributed 67 of the 112 lost matches that day. On the 25th, E and F favored voting. There is only one encounter per condition. Removing either date leaves the other with the same direction of difference.

**Disagreements.** On 25 March the methods picked different peaks 143 times. In those cases the echo line agreed with local history 47 times, with the votes 29 times and with neither 67 times. On 30 March the 125 disagreements split 118, 6 and 1 respectively. This accounts for both differences in total matches. Where the methods agreed they were both consistent with the line in 60 of 149 and 191 of 224 cases respectively.

For an order change we require a strictly intervening peak, counted once even if there are several. On the 25th, local agreed with the reference in 27 of the 77 order changes, joint in 20, neither in 30. On the 30th local agreed in all 44. If we deliberately remove the reference candidate, local and joint substitutes cross another peak in 170 and 177 of 292 cases on the 25th, 143 and 174 of 349 on the 30th. This deletes an option after detection, without removing any waveform.

**After scoring**, we asked whether the losing choice could point to a different click. Among 203 joint misses on the 25th, 95 lay within 4 ms of another listed direct time only, 38 near a predicted return only, 11 near both and 59 near neither. On the 30th these counts were 17, 91, 2 and 42 of 152. This uses all lines on that microphone, including predicted returns without a matched direct peak. Both a competing click and a repeated reflection remain plausible.

## What this leaves open

[A parallel study](https://github.com/DenisSergeevitch/whales2human/pull/4346) on the same recordings forecasts a later arrival from fitted tracks. Our audit works backwards from an observed peak without those tracks. Both studies reuse T-3786 and cannot supply independent replication.

The judge and local history both reward repeated local delays. A shared bias can explain agreement. T-3786 supplies no independent path labels. Neither [T-3878](../bahamas-pairs/README.md)'s withheld receiver nor the [track segment check](https://github.com/DenisSergeevitch/whales2human/pull/4230) establishes each peak's source. Filtering, missed weak peaks, masking, clock drift and a moving animal can defeat any constant offset. Even a true arrival at H cannot say when a second animal heard it. See the [listener guide](../../theories/current/listener-summary.md).

A decisive test needs independent source times and direct and reflected arrivals on synchronized receivers, with ambiguous and missed emissions retained. For a response forecast we would also need the recipient's track, prior movement and shared conditions before the first possible cue. No new encounter, recipient or behavioural forecast here.

## Repeat offline

The [first plan](https://github.com/ormeilu/whales2human/blob/4b7165048a874c74e30d1a09a02be8cdeaf58871/experiments/first-arrival-order/plan.md) was committed locally before scoring. The analysis and recount were completed before opening the draft.

From the repository root with Python 3.11 or later, standard library only, assertions enabled:

```sh
set -eu
p=experiments/first-arrival-order
d=$(mktemp -d)
python3 -I "$p/check.py" > "$d/result.txt"
diff -u "$p/result.txt" "$d/result.txt"
python3 -I "$p/check.py" --cases > "$d/cases.csv"
python3 -I "$p/recount.py" "$d/cases.csv" > "$d/recount.txt"
diff -u "$p/recount.txt" "$d/recount.txt"
```

Expect two empty diffs. Case times are 0.1 ms ticks from recording start. A blank crossing means no intervening peak. Codex wrote the [analysis](check.py) and [independent recount](recount.py). The second uses integer line arithmetic, a moving window for offsets and exhaustive comparison of candidates. It checks all 3,879 queries and both choices, removals, clock changes and rotations on all 641 scored cases. The first implementation of the control mishandled wraparound. Explicit rotation changed the 25 March +18 s count from 80 to 79, leaving both maxima and verdicts unchanged. The second calculation checks the circular distance independently.

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) · NAVSEA Newport and AUTEC, Monaco workshop 2005 via NOAA. WHOI surface observers, clock guidance by Eva-Marie Nosal and [Adam et al. (2006)](https://doi.org/10.1016/j.apacoust.2006.05.013). Archive licence unspecified. Only [@Tenischev's published summaries](../echo-ears/) and the [pinned checksums](plan.md) are needed. No waveform reconstruction or manual choices. The two parts of 30 March are one encounter. Excluding its last two minutes avoids H's known cuts in peak selection, though a reference line near the boundary may still use later sound. Dropping the entire last block leaves 275 local and 188 joint matches.
