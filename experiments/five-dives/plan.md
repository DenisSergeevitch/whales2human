# Which five dives were heard from the boat?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory linkage audit

[#4615](https://github.com/DenisSergeevitch/whales2human/pull/4615)
found that the five dives of whale 4 in May 2016 may overlap
the 133a training day in [#4614](https://github.com/DenisSergeevitch/whales2human/pull/4614).
If a boat file and a tag captured the same train, a match in the
order and timing of individual clicks should beat **the same search**
on every other dive and on reversed times. A shared animal name or
ordinary hunting pace could fit more than one dive.

[Bøttcher et al.](../../SOURCES.md#s785p-pulse-intervals-across-receivers),
Table I and p. 370, report seven dives on one tag, five with 414
selected clicks on both instruments in total. Whale 5 has three
tag dives, two with 46 shared clicks. These totals, the figures,
[seven deep intervals on 133a](../labels-use/dives.csv), 134a's
four, the much shallower 133b and the [photo fits](../tag-names/names.txt)
were seen. The [2016 boat results](../photo-names/after.txt) include
a 109-click file on 12 May and a 22-click one on 13 May.
[#2853](../../theories/failed/own-pace.md) compared average pace
across days. The new test links the same recorded events.
No new encounters, training or reserved data. Group all views of
each date. No causal order, listener, response horizon or stage
change. This is offline after both records.

## Freeze the candidate pool

- Recheck the S785P PDF hash and seek a public mapping by author,
  DOI, deployment, dive or recording identifier. Require a direct
  link to paper whale 4 and the **five selected** dives to claim
  identification. A match to another team's release is a lead.
  Compare the number of deep dives to seven and three. More dives
  can allow subsets. Do not reject a deployment outside these files.
- Use all rows on sw16_133a/b (12 May) and sw16_134a (13 May) of
  [#1666](../labels-use/README.md), SHA-256 over LF bytes
  `0b0cc639d2a9dccf965b1536e9c64f4a338645a966128b54476b2ae7e0f00e6a`.
  Use published start and end seconds, deep if maximum at least
  200 m. Include the last censored interval since we want its start.
  Repeat the count without intervals ending at the published
  [wear limit](../behaviour-labels/deployments.csv). No raw pressure,
  inferred dive ends, posture or raw camera fixes. Use all deep
  intervals with a list. No list for 133b. Use sw16_134ad in
  [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  never the Norwegian sw16_134a. Keep tag seconds sss in
  [start, min(start + 600, end)), regardless of z. A ten-minute
  window gives the boat's first three minutes room after descent.
- Check [S120 and S1645B](../photo-names/plan.md) against the two
  hashes there, clall.txt against [#1338](../click-maker/click_maker.py).
  Follow [#2547](../photo-names/names.py) for all 2016 first-click
  files (A = 2016, B starts with 1, key sheet and stripped D, E
  arrival seconds). Parse YYYYMMDD_HHMMSS after an underscore
  or final _YYMMDDHHMMSS, year 20YY. No 2016 shift. Stop on
  unparseable names. Use only 12 and 13 May. Treat repeated names
  as one by pooling marks across sheets. Never filter on pulse
  intervals, estimated age, name, family, onset match or photos.
  [Known faults](../../tools/known-faults.md) include the 2015
  shift, mixed families, differing sample rates, inaccurate clocks
  and incomplete or shared lists. Do not infer silence or a wearer
  from marks. Use only filename dates, no coda dates.

## Score before comparing names

For each file use finite nonnegative arrivals through 180 s after
its first, following the short comparison in S785P section II D
as a search window only. In both lists sort times, round seconds
to nearest millisecond (ties to even), greedily retain the first
and then the next at least 150 ms after the last retained, etc.
This limits very fast runs and makes matches one-to-one. Use the
same retained train in reverse gap order as a control. Require
at least 20 retained marks spanning at least 20 s on each side,
otherwise abstain. Report all files and misses.

For each boat file search **all** eligible dives on both dates
without using the date or clock to select the winner. Subtract
first retained boat time and the tag dive start respectively.
Fit a scale from 0.996 to 1.004 inclusive by 0.00025 (allowing
changes of range and clock rate) to the boat series, and an
offset 0 through 600 s inclusive by 5 ms. Round both scaled
boat and unscaled tag positions to nearest 5 ms, ties to even.
Count pairs within 30 ms inclusive after adding the offset to
the boat. Divide by the retained boat count, including unmatched
ends. Maximize matches. Break ties by closest scale to 1, then
smaller scale, then earliest offset. For a tie between dives
abstain. Repeat the entire search on reversed boat times.

Keep a timing lead only if it scores at least 60%, beats the
best other dive and the best reversed score by at least 20
percentage points each, belongs on the filename date, and places
the first mark within 120 s of its camera prediction. These are
deliberately demanding descriptive margins, no error probability.
Use the [#2858 fits](../tag-names/names.txt) 09:46:55 for 133a
and 12:00:46 for 134a on the corresponding day. Compare camera
start plus tag dive start plus fitted offset against filename
start plus first boat time. Report the signed difference (tag
minus boat). Also apply this clock check at ±5 s on each origin.
Count distinct dives once. Repeat the scores with 15 ms instead
of 30, and separately with scale fixed to one at 30 ms. Record
losses without replacing the primary rule.

For each lead show the longest run of consecutive matched indices
in **both retained lists** with both unscaled gaps in [250, 1500]
ms. Check also on the original finite times before thinning or
rounding, breaking on any intervening distinct mark and requiring
both raw gaps in [0.25, 1.5] s. Even 48 matched times cannot on
their own separate a direct arrival from a copy or identify the
emitter.

## Independent context and stopping rule

Apply the [photo rule](../../theories/failed/photo-names.md)
separately. For each file take S1645B photos on that calendar day
with F anywhere in uppercase Part and within ±240 s of filename
start. Require exactly one numeric IDN, Adults = 1 on every
such photo and first boat mark 30 to 420 s inclusive after the
latest. Compare to [133a 5987, 134a 5981](../tag-names/names.txt).
Report disagreements or abstentions. Photos helped fit the clocks
so these checks are dependent. Exclude a rival name from the
photo-supported set, preserve timing leads separately.

Report how many of the five slots could receive distinct timing
leads on each candidate, alongside failures and leave-one-date
sensitivity. Count possible five-element subsets of a seven-dive
candidate if unlinked dives remain free, then conditionally if all
linked dives belong to the five. No unique claim from counting.
Independently check the leading matches against the original marks.
Run `python3 -I experiments/five-dives/match.py "$D"` on the three
pinned inputs. Review the [data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No contact or redistribution.
