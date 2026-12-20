# T-69 · Do two whales leave equal time between starts?

**The last interval of the returning voice was a better forecast on all nine recording dates.** On the two dates set aside in May 2018, matching the other voice's delay missed by 2.47 seconds on average, compared with 1.38 seconds using the returning voice's own rhythm.

That result concerns **marked starts**. When we required two recorders to agree about the roles, the sample nearly disappeared. One of the best supported examples actually favored equal delays.

## A forecast you can check by hand

Suppose B starts twice, four seconds apart. A enters one second later. Equal spacing puts B's next start **one second** after A. Keeping B's four-second rhythm puts it **three seconds** after A. All intervals run from first click to first click. No waiting for the last click.

On 20 May, [Gubnitsky et al. (S04)](../../SOURCES.md#s04-may-recordings) file `sw140b_Coda_12`, rows 21 → 22 → 23 → 24, B's period was 6.194 s. A came in 1.080 s after B. **B returned 4.998 s after A.** Continuing its own rhythm missed by 0.115 s, matching the delay missed by 3.918 s. On 23 May the opposite happened in `sw143a_Coda_7`, rows 3 → 5 → 7 → 8. The observed delay was 5.780 s, much closer to 4.578 s than to 0.632 s.

## What two recorders added

We used the concerns raised in [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) and the clock alignment ideas in [#26](https://github.com/DenisSergeevitch/whales2human/pull/26) and [#49](https://github.com/DenisSergeevitch/whales2human/pull/49). We matched openings without looking at roles. The first three gaps must each agree to 2 ms. Keep unique pairs in the single busiest rounded one-second offset bin with ≥3 matches per pair of deployments (files in May). Offsets between clocks are **not** travel times. Never pool duplicate views.

Of 286 links on development dates, 45 credit both wearers. Of 24 in May, nine do. We required the incoming call to be focal on the other tag and the return to be non-focal there. Only **one of 173** development forecasts and **none of the 56** primary May forecasts met that test. Separate May views added the three cases below. Both recordings of each shared call refer to the same event.

| Recorder used for timing | A → B rows | Same starts on other tag | Clock error | Equal error |
| --- | --- | --- | ---: | ---: |
| 29 Apr 2014 · 119a | 3417 → 3419 | 119b · 3512 → 3514 | 2.904 s | 2.014 s |
| 20 May 2018 · 140b file 19 | 11 → 10 | 140a file 15 · 12 → 13 | 4.678 s | 3.405 s |
| 20 May · 140b file 21 | 15 → 16 | 140a file 16 · 19 → 20 | 1.710 s | 1.839 s |
| 20 May · 140a file 16 | 20 → 21 | 140b file 21 · 16 → 17 | 4.481 s | 3.097 s |

The last two rows share a call and have conflicting focal credits in the histories. No row passed the original requirement for complementary roles at **all four** starts. Row order can differ from time order.

**Checking the April pair.** The return also drives much of the duration comparison in [#12](https://github.com/DenisSergeevitch/whales2human/pull/12). [Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues) rows 3413 and 3416 are short three-click histories. After development we allowed two matching gaps within 20 ms of the median offset of the original links. This links them to 3508 and 3511. Across April 29 the relaxed search gives 79 matches versus zero at 20 displaced offsets. [Assayag et al. (S69A)](../../SOURCES.md#s69a-deployment-cross-check) give the candidate wearers as TBB (5759, incoming) and Sally (6052, returning). This is annotation agreement on shared material, not independent identification.

A check of complete calls breaks that match. Row 3419 has five clicks. Row 3514 lists six, but its first four gaps already sum to the listed duration of 1.1542763 s. An extra 6.95 s brings the sum to 8.1042763 s. The first arrivals still agree with the offset. We keep the timing score, flag the count discrepancy and make no correction to #12. A second incoming call at 3418 also complicates interpretation.

**Checking May audio.** After scoring we [specified a level check](https://github.com/laruss/whales2human/commit/ce11bd4409bb347ac8058c7695690f72e4a7b707) using the four [S04 recordings](../../SOURCES.md#s04-may-recordings). On each recorder compare the two calls' median absolute peaks within ±4 ms of the first four marks. Require a twofold local advantage and each signal at least twice its own level 50 ms earlier.

- For 140b file 19 the quieter call on the other recorder reached only 1.954 times its comparison level.
- For 140b file 21 the local advantage there was 1.955.
- Only the last row passed. The local advantages were 4.845 and 5.507. B returned after 6.320 s, beyond both predictions. The previous B period relies on a disputed credit. Another non-focal start, row 22, also preceded that return.

Recording levels can saturate, and intensity may have informed the annotations. Reflections, pooled voices and uneven visibility remain possible. Relative loudness cannot demonstrate who heard a call. The test in identifiable pairs remains **inconclusive**.

## Where the rule failed

The [first plan](https://github.com/laruss/whales2human/blob/9c8343fd2a184b5c91793930bd6acac59ac1c6bc/experiments/equal-delay-plan.md) fixed the forecasts and the [transfer lock](https://github.com/laruss/whales2human/commit/8d3f2222befdadcb751b6bf2d6084323f9f8ea67) preserved the development failure. No parameters were fitted. [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) tested how recently another voice entered. Here we test the stronger claim that the two waits match. The seven development dates overlap [#60](https://github.com/DenisSergeevitch/whales2human/pull/60). May was separate from that work but used by other contributors. We excluded all six F04 dates.

Mean absolute error in milliseconds, averaging within date before giving dates equal weight. “Shifted” replaces each incoming delay with the preceding one, wrapping within runs of scored starts no more than 60 s apart in one recording.

| Date | Equal wins / forecasts | Own clock | Equal | Shifted |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/4 | 520 | 2,752 | 1,727 |
| 2014-04-24 | 0/5 | 453 | 1,103 | 982 |
| 2014-04-29 | 2/5 | 1,175 | 2,465 | 1,425 |
| 2015-03-02 | 25/99 | 937 | 2,179 | 1,940 |
| 2015-03-19 | 5/13 | 1,914 | 2,022 | 2,144 |
| 2015-03-26 | 5/31 | 806 | 2,752 | 2,332 |
| 2015-03-31 | 1/16 | 528 | 3,492 | 3,125 |
| **Development** | **38/173** | **905** | **2,395** | **1,953** |
| 2018-05-20 | 6/29 | 1,064 | 2,313 | 1,952 |
| 2018-05-23 | 6/27 | 1,694 | 2,632 | 2,654 |
| **May** | **12/56** | **1,379** | **2,472** | **2,303** |

- The planned saving was ≥100 ms. Removing any development date left a loss of 1,245–1,721 ms. All 128 development and all four May date-sign assignments were at least as favorable as observed. The dates may share whales. Removing the busiest file on each May date still lost 1,917 and 1,699 ms respectively.
- Moving only a quarter toward equal spacing missed by 1,039 ms in development and 1,438 ms in May. Moving the same fraction toward a generic two-second delay scored 855 and 1,277 ms. Ordinary variation in pace is a plausible rival.
- Requiring no continuation of the previous B call after forecast time and no B return within 500 ms of A left losses of 1,085 ms (123 cases) and 854 ms (44). Removing double credits left 171 and 56 forecasts with losses of 1,479 and 1,093 ms. Excluding intervening non-focal starts after development left losses of 1,680 and 1,443 ms. These retrospective checks use information unavailable at issue.

## Who qualified?

Use local wearer labels for B and the first incoming non-focal onset for A. Issue 150 ms after A on B's recorder. Require B's last period P of 1–10 s and an incoming delay L of 0.25–6 s with at least 0.25 s left on B's clock. Forecast L versus P − L, bounded to 0.15–8 s after A. Require no B click from 50 ms before A through issue, no competing start within 2 ms and no already observable two-gap echo within 1 s. Score the first subsequent marked B start within 8 s of A. This selects for ongoing exchanges and excludes overdue entries. It cannot predict whether B will respond.

| Accounting | Development | May primary |
| --- | ---: | ---: |
| Labelled starts | 2,491 | 427 |
| Non-focal starts | 1,525 | 192 |
| Missing two prior B starts | −324 | −25 |
| Later A in same interval | −681 | −58 |
| Period outside bounds | −54 | −10 |
| Timing outside bounds | −136 | −23 |
| B already active | −121 | −14 |
| Competing start or possible echo | −1 | 0 |
| No marked return in time | −35 | −6 |
| **Forecasts / runs** | **173 / 52** | **56 / 13** |

Eight May sheets with 243 starts lacked focal labels. The separate views supplied 10 forecasts from 49 incoming calls on 140a and seven from 34 on the omitted 140b sheets. Missing annotation does not establish silence. See the [replay and source rows](../../experiments/README.md#equal-delays) for all exclusions and errors.

**Retire the exact rule for these marked returns.** The next test needs new simultaneous tags with independent confirmation of both earlier B starts as well as the incoming call and return. [Decision log](../../experiments/equal-delay-plan.md) · [PR #69](https://github.com/DenisSergeevitch/whales2human/pull/69)
