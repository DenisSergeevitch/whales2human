# W02 · Five clicks and a long dive

**The first five clicks gave a useful clue to how long the caller would stay down.** That clue might be available to another whale. We have yet to show that a listener uses it.

For each of 45 excursions off Dominica, take the first eligible call assigned to the whale wearing the tag. When its fifth click arrived, the tag had to be deeper than 10 m. Start the clock there. A return means spending five continuous seconds at 10 m or shallower.

| First to fifth click | Away at least 20 min | Back sooner | Median time to return |
| --- | ---: | ---: | ---: |
| Under 0.5 s | **19** | 1 | 46.1 min |
| At least 0.5 s | **2** | 23 | 2.3 min |

## The five trips that matter most

A simple forecast gets **42 of 45** right. Exchanging fast and slow labels among excursions recorded by the same instrument gives **26.24** correct on average. The calls come from 12 instruments over seven dates. Five dates have a nonzero advantage over the exchange baseline. All five favor the sound forecast. Flipping the five nonzero whole-date effects gives one equally favorable arrangement in 32. The [equal-date sensitivity](dive-equal-date.md) reports the all-date raw count (4 of 128, reduced 1/32) and equal-date weighting; it is exploratory and adds no encounter.

A second forecast asks only whether the tag was already descending at least 0.9 m/s before the call. It gets **43 of 45** right. Both forecasts were right on 40 trips. Their five disagreements all come from two days.

| Date | Sound alone right | Movement alone right | Rows in the dialogue CSV |
| --- | ---: | ---: | --- |
| 2 March 2015 | 1 | 2 | 232, 514, 1197 |
| 31 March 2015 | 1 | 1 | 2472, 2552 |

These are the trips a critic should examine first. A large raw association leaves little information about whether the sound adds anything once the animal's motion is known.

## How we read the tag

- Use the development dates and usable tag-wearer assignments with at least five clicks. Exclude ambiguous duplicate assignments and conflicting click times. An excursion runs between sustained visits to the shallow band. Require at least 20 minutes plus five seconds of future coverage.
- Use the trailing median of five 10 Hz pressure samples. Estimate descent speed from the change between six seconds and one second before the first click. Pressure increases with depth.
- The [event manifest](../experiments/dive-events.csv) fixes the 45 selected calls. Row numbers include the header as row one. The [replay](../experiments/README.md#dive-forecasts) reconstructs all three decisions on these rows. It leaves the original call selection fixed.

The half-second rule and the 20-minute horizon were specified after earlier explorations of these dates. The longest short trip had 13.43 minutes remaining and the shortest long trip 36.44 minutes. A wide range of cutoffs would separate them. There is no basis for a precise time message. Repeated tags may capture the same exchange, and a tag label can misidentify the caller.

**Caller check.** A later [voice marker audit](../theories/current/voice-marker.md) found that rows 2100 and 2152 (31 March 2015) have a pulse interval closer to another whale's than to the labelled wearer's usual value, in both tag views. This is evidence of a possible caller mismatch, not proof. As a sensitivity analysis, without them the sound forecast is 40/43 and movement 41/43. Eight of the 45 rows could not be checked: six are missing from the IPI table and two come from a tag with too few codas for a signature.

[Sharma et al. dialogue records](../SOURCES.md#s01-dominica-dialogues) · [Jacobs et al. sensor data](../SOURCES.md#s06-depth-and-posture) · [The posture counterexample](../theories/failed/descent-command.md) · [How to test for a listener response](../theories/current/dive-intention.md)

**How many whales?** The 12 tags were worn by **10 whales**, by the wearer names in [S19A](../SOURCES.md#s19a-retagged-deployment). FORK wore three of them (sw078a, sw085a, sw090b, on three of the seven dates) and supplied 16 of the 45 trips; four whales gave one trip each. Six whales had both fast and slower openings. The within-whale evidence comes mainly from two of them: FORK (15 correct against 8.25 expected, exact p 0.001) and PINCHY (9 against 4.56, p 0.008). On 31 March, though, two of PINCHY's trips and two of FORK's are the same dives: on the published clock offset both tags record one exchange (codas 54 s and 6.7 s apart) and both whales then go down. Counted once, PINCHY gives 7 of 7 against 4.14 (p 0.048), and 6 of 6 against 3.33 (p 0.067) without its two disputed rows, which are also PINCHY's; FORK stays at 14 of 14 against 7.57 (p 0.0005). Under the published within-tag exchange, the other eight whales give 18 of 20 against 12.22 (p 0.017), and without ATWOOD as well 11 of 11 against 7.67 (p 0.083). All six whales with both kinds of opening reach their expected count, a chance of about 0.02 if they were independent; JOCASTA, NALGENE and TWEAK alone are at chance level, and the effective sample is small. Earlier descent behaves the same under every grouping, so none of this separates the sound from movement. The planned within-whale null (42 against 25.03) is looser than the within-tag one and adds no control. Its frozen verdict, "spread over whales", overstates the case (corrected after review; the shared dives were found in a second review). This is an exploratory recount by @aklto of the same trips. [Plan, method and counts](../experiments/w02-whale-plan.md) · [replay](../experiments/README.md#w02-by-whale).

[Opening replay and two-row sensitivity](../experiments/source-replay.md) · [#139](https://github.com/DenisSergeevitch/whales2human/pull/139). Excluding the two candidate disputes in #71 leaves sound at 40/43 and movement at 41/43. Caller identity remains uncertain.

[Applying the same rule to another whale's calls](../theories/failed/long-return.md)
gave 30/34 correct for the tag wearer against 32/34 from its own earlier
descent. Twenty-five trips also appear in the caller sample above.
