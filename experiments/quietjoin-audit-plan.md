# Do the clip boundaries and strong clicks point to a different catalogue entry?

T-789 · 21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Earlier timing and spectra](../theories/current/quietjoin.md#can-one-coda-identify-a-march-clip)
left two disputed single-channel fits to 493 and 494. Neither one
passed on both channels. A recording cropped around another coda can
contain incidental peaks matching several March marks. Before checking
their boundaries, test whether the proposed calls fit the crop and look
for competing dates. No clock links inferred from consecutive filenames.

Reuse [T02's duration and power checks](recipient/wham.py) on all 1,501
S07 clips. Consider every S01 DominicaCodas.csv entry with five to ten
marks, positive gaps and a consistent summed duration within 2 ms.
S01 includes the archive from 2005–2012 as well as later entries.
Check March 31 by date and cross-reference the two proposed coda
numbers, 7107 and 7263, against S19A rows 2180 and 2330. Require the
complete call plus a half-second on each side to fit within two samples
of the file length. Report separately a wider allowance of 0.5 ms
extra on the total length for rounded durations. Use the published
duration for this edge test. Independently compare summed gaps.

For each eligible duration use the T02 wide-band power check with
pooled channels. Require a peak at least 100 times the median within
2 ms of each expected mark from 0.5 s, with peak errors spanning
at most 1 ms. Reject ambiguity from reversed or nontrivially rotated
intervals passing on the same file and candidate. Require one surviving
row per file and one surviving file per row. Separately check each
channel, both disputed fits ignoring edges, and controls 1258 and 1260.
Check the edge counts and power computation independently. Record
successes by rate, crop rule and date and all placements of 493 and
494. Abstain on a broken control.

Even a unique alternative is only a lead. A failed edge excludes a
specific crop convention. Other excerpts remain possible.
No clip reassigned, no original authenticated, no new biological
encounter, caller or receiver inferred by this search alone.
