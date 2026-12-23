# Choices fixed before any outcome was computed

Already looked at when writing this: column layout, call counts per recording, record lengths, first and last
pressure samples, impossible pressure values, time of the last 10 m crossing per tag. Not looked at: any return time,
any fast/slow count, any descent speed.

1. **Wearer.** `Whale == 1`. Tag is the first six characters of `REC`. Only the 13 development tags.
2. **At least five clicks.** `nClicks >= 5` and ICI1..ICI4 all above 0.
3. **Fifth click.** `TsTo + ICI1 + ICI2 + ICI3 + ICI4`. Opening duration is the sum of the four gaps. Fast is strictly under 0.5 s.
4. **Ambiguous duplicate.** Two rows of one tag with the same `TsTo` and different whale numbers (four pairs in the file):
   the sound's owner is unclear, so both rows go. Overlapping calls with different start times stay.
5. **Conflicting click times.** The gaps do not add up to `Duration` (over 2 ms) or their number is not `nClicks - 1`. Such rows go.
   Also read as conflicting: a wearer call that starts before the wearer's previous call has ended.
6. **Pressure.** First sample replaced by the second, then trailing median of five samples (this sample and four earlier;
   fewer at the start). Depth at time t is the last sample at or before t, `floor(10 t)`.
7. **Shallow** is <= 10 m, deep is > 10 m, on the filtered trace.
8. **Sustained visit** is at least five continuous seconds shallow = 50 samples at 10 Hz. The same rule bounds excursions
   and defines the return. Shorter shallow spells stay inside the excursion.
9. **Excursion** is the stretch between two sustained visits. The stretch before a tag's first sustained visit has no
   observed beginning and is not used. The last stretch may be open at its end.
10. **Return time** runs from the fifth click to the first sample of the sustained visit, not to the end of its five seconds.
    The extra five seconds of required coverage exist to confirm a visit starting at 20 min. Away means >= 1200 s.
11. **Possible tag release.** Most records end in one long shallow stretch, when the tag may already float free. The usable
    trace stops at the last sample deeper than 10 m. A record that ends deep is used to its last sample.
12. **Coverage.** Fifth click + 1205 s must not pass the end of the usable trace. No return seen before that end:
    the time to the end is used in the medians (this is the start of the final surfacing) and the excursion counts as away.
13. **First eligible call** is the earliest call that passes 1-5, is deep at its fifth click, has coverage, and has
    pressure six seconds before its first click. An ineligible call is skipped, not disqualifying for the excursion.
14. **Descent speed** is (depth at first click - 1 s minus depth at first click - 6 s) / 5. Descending is >= 0.9 m/s.
15. **Expected right for sound.** Per tag with n excursions, F fast, S slow, A away, B back: (F*A + S*B)/n, summed.
    This is the exact mean over all label exchanges.
16. **Dates** are the tag's recording dates as listed. **tags** and **dates** count those with at least one excursion used.
17. **Medians** over all used excursions of each kind, in minutes, including those back sooner than 20 min.
