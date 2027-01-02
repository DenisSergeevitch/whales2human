# T-5993 · Which track made a buzz on the second recorder?

**An earlier minute of clicks linked the two recorders' labels for one of ten possible buzzes. The labels agreed in that case.** Six bursts started too soon after the recordings began to overlap. Even perfect tracking could not have reached our planned six. The labels use later clicks, so this is a retrospective check.

@Shalimov04 with OpenAI Codex, 27 December 2026. Exploratory check of [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) with [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [T-3249](https://github.com/DenisSergeevitch/whales2human/pull/3249). [Plan, input versions and call times](../../experiments/buzz-crosscheck/plan.md) · [Recount](../../experiments/buzz-crosscheck/check.py) · [Movement and hunting](../current/listener-summary.md).

[Reproduce the result](../../experiments/README.md#t-5993-buzz-crosscheck) · [#5993](https://github.com/DenisSergeevitch/whales2human/pull/5993)

## One comparison we could make

A feeding buzz is a rapid series at the end of a chase. On 2 November 2019, recorder 384 heard a likely buzz 147.17 s into file 16:06:18 UTC. Recorder 705 heard one 475.78 s into file 15:59:57. After the clock correction they began 1.39 s apart. The earlier, ordinary clicks linked track 0 at 384 to **3** at 705. Switching partners would give **2**. The second list assigns it to **3**. Both lists call the buzz firm.

We started from 145 pieces where both recorders were running with tracks, 24 flagged series on 384 and 20 on 705. The closest pairing rule of @lemonleks yields ten time coincidences as in #4066. The [catalogue](../../tools/whale-buzzes.md) also compares runs of peaks between recorders. Our ten come from times alone. On 5 November one 384 mark could pair with either of two 705 marks (0.54 or 2.96 s apart). It took the closer one. No earlier track qualified for it.

## Where the other nine went

The catalogue uses clicks up to 40 seconds on either side to assign a buzz. We sought a complete minute of earlier matched clicks ending at least that far before the first detection. Of four bursts with room for it, one had no full pair, two had competing pairs and one passed. No swap or contradictory assignment was observed. This is a failure of **coverage**, with no evidence about the error rate of the missing nine.

| Date in 2019 | Coincidences | Earlier two-track forecast | Correct after omitting date |
| --- | ---: | ---: | ---: |
| 30 Oct | 5 | 0 | 1/5 |
| 31 Oct | 1 | 0 | 1/9 |
| 2 Nov | 3 | 1 | 0/7 |
| 5 Nov | 1 | 0 | 1/9 |

Allowing competing pairs gave three agreements, using the minute of the sound gave two, and requiring the [stable grouping](../current/ble-stable-pairs.md) gave no forecast. Shifting the 384 correction to −52 or −50 seconds left nine or eight coincidences. Each kept the same single forecast. Neither shift recalibrates the track links.

**After the score**, we asked whether the second animal could have a full minute of prior history and another of follow-up with the same 40 s buffers. All 145 pieces lasted at least 200 s, enough on paper for an instantaneous event. Of the ten actual events, four left room before and six after. **None left room for both.** The one match had only 57.93 s from the later marked end to the end of joint recording. Both clock changes still gave zero. This concerns these file pairs and these buffers only.

## What remains open

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences through NOAA NCEI. @lemonleks supplied the track summaries and buzz labels, @eugeneasib the two-recorder links. This reuses their observations. A separate local recount using integer microseconds reproduced the counts and the chosen partner. Its first check assumed unique time candidates and stopped at the 5 November ambiguity. The recount then applied the planned nearest-first rule. The same agent wrote both programs.

These are catalogue labels. Tracks use later clicks, a shared echo could travel on two paths, and agreement cannot establish who heard what. We did not test a response. On new recordings start with continuous overlap long enough to make the earlier and later windows possible. Identify both directions before the event on independent channels, then keep B's behavior even when its usual clicks fade.
