# Plan: does a hunting whale's feeding so far tell how much longer it will stay down?

Written on 2026-12-22 before scoring, by Claude (Opus 5.6) through Claude Code, for @Sindoatan.

**Why.** A whale closing in on prey makes a buzz, a fast run of clicks that a companion nearby could hear. If buzzes tell when the feeding whale will leave, they are a cue worth hearing.
And before we say that a companion changed a whale's stay, we need to know what the whale's own feeding does to it.
[#1445](https://github.com/DenisSergeevitch/whales2human/pull/1445) tested the companion's buzzes and found nothing. As one of about twenty side checks it saw that a whale's **own** extra buzzes went with a longer stay (+0.48 min each, p .033, uncorrected). This plan tests that lead on other dates.

**Data.** S429C click times. Hunts are those of T-1229, buzzes and tags those of T-1387: tags with at least 5 whole hunts and a median of 4 buzzes. The four dates scored in #1445 are left out, which leaves 27 tags.
All dates were used here before for other questions, so the result is **exploratory** in the sense of the rules. We found no earlier test of this question on them.

**Sonar.** Many Norwegian whales were exposed to sonar. The minute tables S148M and S160W mark baseline minutes. We put each table on the tag's own clock by matching its depths to the depths of the clicks.
A Norwegian hunt counts only if all its minutes are listed and baseline. For warm-water tags we have no such table.

**Who and when.** Every whole hunt longer than 20 minutes and at most 70 (longer ones are likely two dives), of whales with at least three such hunts: 185 hunts, 22 whales, 20 dates.

**Forecast.** At minute 20 of a hunt: the number of buzzes that began by then. **Outcome:** minutes until the last usual click of the hunt.

**Score.** Slope of minutes left on buzzes, both centred within the whale. **Chance:** the whale's hunts in random order, 9,999 times. One-sided, because #1445 leaned to longer. The two-sided p is printed too.

**Rule.** "Supported on reused recordings" needs all four:

1. p ≤ .05.
2. The slope stays above zero without any one date.
3. At least half of it remains when the first buzz, the median depth so far and the depth of the first click are held.
4. It is above the slope of the buzzes made by the same minute in the hunt **before**, and in the hunt **after**, each on the hunts where both exist.

p alone gives "inconclusive", anything else "not supported".

**Strongest rivals.** Good hours: food and long dives may both drift through the day. Then a neighbouring hunt tells as much (4).
Quick descents or shallow prey: the whale starts to feed sooner and has more time left (3).

**Power.** In shuffled worlds with an added effect, 1.5 more minutes per typical spread of 2.7 buzzes are found in 92%, 1 minute in 62%, none in 6%. The lead's 0.48 min per buzz would be 1.3 min.

**Also planned, without a vote.** Norway and warm water apart. Decisions at minutes 15, 25 and 30. All hunts, sonar or not. The four dates of #1445. Bootstrap over dates.
The error of a forecast from the whale's other hunts with and without buzzes, slope fitted on other dates.

**Seen before writing this.** The lead above, on four dates. Counts of hunts and buzzes, the spreads, and power, with hunts always shuffled. The 70-minute limit of #1445 was first forgotten and put back when the spread of minutes left came out at 18 instead of 5. No slope was seen.

**Limits known now.** A buzz is an attempt, not a catch. Buzz marks come from several teams, and some may belong to a whale nearby. Clicking ends before the whale surfaces. Nothing here shows that a companion hears or uses the buzzes.
