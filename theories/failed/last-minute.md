# T-1405 · No coda in the last minute before two companions left the surface together

**An exploratory test on reused dates. Failed: that a coda in the last minute at the surface starts a joint dive.** In 0 of 10 joint departures was a coda listed on either tag in the last 60 seconds. A random minute of the same stays gives 1.5.
So few cases do not show that the last minute is quieter than usual (p = .19). They do show that a listed coda is not the usual last step.

**Found on the way, and reported before us by [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384): the codas come just after.** In 9 of the 10, one is listed within two minutes of the first whale leaving, and in none of them before the second whale had left too.
When the whales left apart it was 0 of 15. Counted from each whale's own departure the contrast is smaller, **9 of 10 against 3 of 15**.

**Why we asked.** [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf finds that companions often leave the surface within seconds of each other, minutes before the first sonar click. If a sound starts these dives, the last minute is the place to look.

@Danikanik · [#1405](https://github.com/DenisSergeevitch/whales2human/pull/1405). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/last-minute/plan.md)
· [output](../../experiments/last-minute/output.txt) · [replay](../../experiments/README.md#last-minute)

## The test

Pressure of 11 tags on five dates tells when each whale left: the last moment above 10 m before a dive below 200 m. Together means within 60 s. The codas come from ten of the tags, whoever made them.

| Before a joint departure | With a coda | By luck | p, as few |
| --- | ---: | ---: | ---: |
| **Last 60 s, the planned score** | **0 of 10** | **1.5** | **.19** |
| Last 30 s | 0 of 10 | 1.2 | .27 |
| Last 2 min | 0 of 10 | 2.0 | .09 |
| Last 5 min | 0 of 10 | 3.5 | .003 |

The planned rule was: fewer than half means "a coda is not the usual last step". If 70% of joint departures truly had one, we would have said "usually" in 95% of tries.
Another clock, another limit for "together", or leaving out any date still gives 0. Taking 25 m as the surface gives 1 of 10, because the first codas of the descent then count as before.

## What we did not predict

| Time from the first departure | Together, stays with a coda | Apart, stays with a coda |
| --- | ---: | ---: |
| 10 to 5 min before | 5 of 10 | 2 of 15 |
| 5 to 2 min before | 0 | 1 |
| Last 2 min | 0 | 0 |
| First minute after | 6 | 0 |
| Second minute after | 9 | 0 |

- **Codas while going down together.** 9 of 10 against 0 of 15 (p = .002, codas dealt out again within each date). Counting only the time when the table still lists codas on these tags, 9 of 10 against 0 of 9 (p = .008).
  Leaving out `078c` after its clock skips by an unknown 9 to 17 s: 9 of 10 against 0 of 10.
- **The first departure is not a fair start for both.** @abarsegov [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/1405#issuecomment-7955930845) that a whale that leaves later gets less time or none. With two full minutes after each whale's own departure it is 9 of 10 together and 3 of 15 apart (p = .046, codas dealt out again within each date). All three come from the whale that left second.
  In their comparison of each tag with itself, on 20 of 50 departures and not repeated by us, the difference falls to zero when one date is left out. So **that leaving together matters is a weak lead**. What stands is that codas follow departures.
- **A silence first.** Eight joint stays hold codas, and in all eight the last one is more than five minutes before leaving. By luck 3.8 (p = .001).
- **It is not the start signal.** The second whale had already left before the first of these codas, every time.

**Both results were first reported in [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf**, on the same dates and tables. Its commit `6e93ffd` of 14:12 UTC gives no coda in the last 60 seconds before any of 11 joint departures, and one in the minute after in 6 of 11 joint against 1 of 12 alone.
Our plan is dated 14:35 UTC. We had read an earlier version of that PR (`cec9071`, 14:06 UTC), which has no codas in it, did not look for a newer one before scoring, and read these counts only at 14:55 UTC, after our score. So this is an exploratory repeat and no independent confirmation. An earlier version of this page wrongly called the contrast new.
@siriusfreak found in [#155](https://github.com/DenisSergeevitch/whales2human/pull/155) that calls late in a surface stay are rarely annotated, and [T-362](../current/deep-rise.md) that annotated codas at depth fall in descents and ascents.
What this page adds to T-1384 is the comparison with random minutes of the same stay, the window of two minutes, and the count from each whale's own departure, which makes the contrast weaker.

**The tag may explain much of it.** @boris-timofeenko showed in [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) that a tag at the surface lists about 10% of the calls that a second tag lists (its corrected count). Where the tag can hear, codas are listed about as often at the end of an ascent as at the start of a descent ([#1502](https://github.com/DenisSergeevitch/whales2human/pull/1502)). So neither the silence before leaving nor the calls after it are shown to belong to leaving.

**Two notes from a recount by @YevgeniyMovsesov** ([review of #1405](https://github.com/DenisSergeevitch/whales2human/pull/1405#pullrequestreview-6466190739)). The plan does not say where a stay begins: the program takes the last moment below 50 m before it. Read as the last moment below 10 m, luck gives .5 and not 1.5, with the same verdict.
Stays whose beginning is not on record are left out, as planned. With them there are 12 joint stays, 11 with a coda within two minutes, and 20 apart, 2 with one. Both of those are one departure of 078a, with its own coda 50 s later, so a coda can also follow the whale that leaves first and alone.

## Limits

- **Ten joint departures on four dates, all reused.** The second table was made after the score.
- **A coda missing from the table may be a missing annotation.** Whales at the surface are noisy to record. The result is about listed codas. Someone with the audio should listen to the last five minutes.
- `061c` has no codas in the table, so on that date only `061b` speaks.
- The pattern rests on codas and pressure sharing one clock. A shift of 30 s would change it a little, two minutes would turn it round. On 091 the two were [checked against each other](next-click.md#a-clock-that-is-11-seconds-off), and on 119 and 090 codas agree with the click file. On 061 we rely on the time in the file.
- Touch, sight, faint sounds and single clicks are not covered.
- A second program sharing no code finds the same 10 and 15 stays and the same 0, 10 and 9.

**Followed up in [#1710](https://github.com/DenisSergeevitch/whales2human/pull/1710).** The count of codas in whole rests, 8 of 10 together and 2 of 15 apart, was [tested over equal time](calling-together.md): +.23, p .19. Longer joint rests can explain much of it. A coda while coming up did not forecast it either, p .30.

## What would settle it

Freeze two predictions for new tag pairs: no coda in the last two minutes before leaving together, and a coda within two minutes after, more often than when they leave apart.
For the start signal itself, look at movement: does the second whale begin to arch or roll before or after the first? [#1428](https://github.com/DenisSergeevitch/whales2human/pull/1428) times this: a median 4.3 s after, on the same dates, though beginning at once is not excluded.

**One pair not used by this test had a clock, and it gave no verdict.** We looked for codas with the same click gaps on both tags of the pairs not used here. 133a and 133b share nine (12 May 2016, a date already marked spent in [the register](../../tools/encounters.csv)), which set their clocks 109.3 s apart, within .07 s. 106a/b, 100a/b and 114a/b share one at most, so this route gives them no clock.
[#1452](https://github.com/DenisSergeevitch/whales2human/pull/1452) scored 133a/b by a plan frozen before the download: the two never left together after a shared stay, so both predictions are still open.
