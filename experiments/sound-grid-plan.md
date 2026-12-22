# Are repeats still sensitive to rounding when we time the sound?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#962](https://github.com/DenisSergeevitch/whales2human/pull/962)
found one later repeat on the May S04 worksheets and 26 after
rounding gaps to milliseconds. We know that result and previous May
audio studies. No waveform repeat scores seen. The rival is that the
effect depends on where the annotators placed marks. This checks
measurement within calls. No caller, recipient or response inferred.

Check hashes for all 27 launch S04 mono FLACs and first worksheets
(Gubnitsky et al.). Keep #962's five-mark minimum, first view of
duplicates, first eight marks or through the end if shorter. Use
every row for competing marks. On each complete 60 kHz waveform
locate local maxima of the sum of squared first differences over
13 samples. Use the right sample of each difference and a centred
window. Require a unique maximum within 2 ms either side, at least
four times the median of the same energies 5 through 12 ms away
in both directions and positive. This detector uses no annotation
or interval cue. Repeat with absolute first difference as a second
picker using the same ratios and times.

Match each worksheet time rounded to a sample to a peak within
1 ms. Exclude calls with a competing row's mark within 2 ms of
a used mark. Require complete search coverage including controls.
Use exactly one peak per mark and at least 1 ms between picks.
Compare complete trains against moving all marks by +17 or −17 ms
in the same recording. Primary sample requires energy picks, check
both pickers on common calls. Also compare sheet decimal times
and nearest sample on the same rows. The picker may time a later
pulse or reflection. Matching marks still uses the original rows.

At click four define early repeat as equality among the first three
gaps. The primary label is any later gap through gap seven equal to
one of those three. Compare exact sample differences to independent
gap rounding to 1 ms, half up, and to rounding click times then
differencing. Average click rounding across all 60 offset classes.
Report later gains and losses separately, retention of new matches
under click rounding, and overlap between pickers and worksheet.
Recount with separate peak selection and grid arithmetic.

For each day require at least 30 primary calls and at least twice as
many as the larger shifted count, with an excess of at least 10.
Expect both rounding methods to increase the later rate by at least
one percentage point on each supported date. A miss retires transfer
across May. Apply the same checks on common rows for each picker
to claim robustness. Otherwise inconclusive. Report by file, date,
omitting each file, and the two single-date results as limits on
equal-date averaging. Record discordant cases. No fitting or reserved
data. Two dates cannot establish population replication.
