# Can spectra recover a temporal pairing on different clicks?

#202 contrasted same-event spectra on tags and a stationary array.
#1185 and #1205 used supplied event correspondences. #1600 links
anonymous tracks across bottom landers from timing alone. Here hide
that link and ask whether spectra on different clicks across landers
recover it beyond peak level. Prior inspection found 16 windows with
two or more unique links on four file pairs and three dates before
late-mark filtering. No spectral pairing scores yet.

Use the 14 transfer pairs in alitsvin/whales2human at
c14b613eaa10c27ad0e2dc7a7128647687c0b849. Keep #1600 training links
from AMAR384 [2,7) in each 15 s window, dropping every collision.
For each linked history on 384 use all [2,7) marks. On the linked 705
track require at least three marks in [10,15) after the coarse -51 s
correction alone. The maximum local lag is two seconds so the two
summaries cannot feature the same aligned marks under that correction.

For each unordered pair of retained links, take coordinatewise medians
of channel 1 #1435 spec_full (12 bins) per track. Prefer the mapping
with smaller summed squared Euclidean distances, giving half for ties.
Compare to median amp_pk_db the same way. Also report spec_bp, cepstral
lag and a background control using spec_full 50 ms before every mark.
Average pairs within window, windows within file, files within date and
dates equally. Report counts and raw outcomes, omit every date. Require
at least 10 windows across >=3 dates and >=4 files, accuracy >=70%,
gain >=10 points over level and background, positive gain over both
on every omission. Report all date-wise label reversals as a reference
for the spectrum advantage over chance. Do not treat repeated windows
as independent. Also restrict to links with at least one #1600 guarded
held hit on each track. This is a label sensitivity only.

Matching a local timing association cannot establish individual ID.
Channel orientation, level-dependent noise and autocorrelated behavior
can all create persistent track-specific spectra.
