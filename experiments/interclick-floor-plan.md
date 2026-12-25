# Do delays from paired marks also align the sound between clicks?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory plan before scoring

Within paired-tag codas, compare high-pass energy changes between marked
clicks against shifted versions of the same background. [#603](https://github.com/DenisSergeevitch/whales2human/pull/603) checked pulse
order and [#655](https://github.com/DenisSergeevitch/whales2human/pull/655) used noise labels. Here the target is shared short-scale
variation when marked pulses are removed.

Reuse [S04](../SOURCES.md#s04-may-recordings), including previously inspected
timings and sound. Use the seven paired-tag clip files on 20 May (one day).
Use first-sheet rows as anonymous tracks and round marks to 60 kHz samples.
No fitting. Repeated clicks, paths and clips on one date cannot supply
independent encounters. This tests measurement. There is no secure individual
or recipient assignment, hearing test or behavior forecast.

Use the known [#603](https://github.com/DenisSergeevitch/whales2human/pull/603) links. Among equal-length rows with ≥4 marks, require
every corresponding gap to agree within 2 ms across tags and a unique partner
each way. Require at least four unique pairs in the clip pair and first-mark
time difference within 15 ms of the median of the other links there. These
timing-selected pairs can share alignment even if spectra differ.

After the fourth mark on each tag, inspect each of the first three
inter-click gaps. Take as many whole 2 ms bins as fit after excluding 30 ms
at either end, same count and left origin relative to each preceding mark
across tags. Require at least 30 bins and no other mark within 20 ms of the
segments. Define energy as mean squared first difference inside each bin (a
high-pass weighting), adding one squared PCM unit before taking logs.
Correlate the two log sequences at zero shift. Compare with the mean
correlation after circularly shifting B by ±5 and ±10 bins. Retain only
nonconstant sequences. Average gaps within pair, then pairs equally within
each clip pair. Shared sharp sounds could remain between marks, but
tag-specific noise and propagation changes could erase any alignment.

Seek mean zero-shift correlation ≥.10 and at least .05 above shifts in
**each** supported clip pair. Require two clip pairs each with ≥3 linked rows
contributing, else inconclusive. Retire if missed. Repeat using raw squared
amplitude, dropping the loudest 10% of bins on each side before each
correlation (exclude union), and starting 50 ms after the preceding mark with
the same end margin. Show a whole-row decoy by rotating B rows in A-onset
order within clip pair and comparing common bin prefixes for corresponding
gaps. Unmarked clicks and copies need not be noise. Marks may have been
placed using the same sounds.

Report losses, exclusions, file dependence and examples. Recount the primary
comparison separately with another decoder. Require new recordings before
generalizing.
