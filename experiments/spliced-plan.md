# Can two continuations be returned to the right openings across a missing interval?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Given the first three gaps of each of two marked codas and their
two unordered continuations (gaps five and six), hide both fourth
gaps. Identify which continuation belongs with which opening.
A local speed estimate may be more useful than typical opening
speed if tempo changes persist across a missing interval.
[#671](https://github.com/DenisSergeevitch/whales2human/pull/671)
tested a ratio forecast after a known pause.
[#654](https://github.com/DenisSergeevitch/whales2human/pull/654)
recovered one click with known context. Our hidden variable is the
pairing itself, after seven marks. This synthetic reconstruction
cannot identify a caller, listener, echo or natural annotation error.

Use [Hersh et al. S02 v2](https://osf.io/download/9hwmj/?version=2)
and separately [Beguš S03](https://osf.io/download/tgn2u/), SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
and `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
Both sources have been repeatedly examined. No model fitting.
Check valid dates and unique (date, grpvar, coda_number) or
(date, codanum). Require six positive finite gaps within nclicks
where supplied. Stratify by date and exact number of contiguous
positive gaps from the start, respecting nclicks. Within each group
sort by median first-three gap (ties by CSV line) and pair adjacent
calls without overlap. Drop leftover calls. Neither withheld gap
size nor any continuation value determines pairing order.

For each matching, sum squared differences between log opening pace
and log continuation pace across the two links. Continuation pace
is the geometric mean of gaps five and six. The reference uses
the median opening gap, the candidate uses gap three alone. Also
compare the first gap alone. Prefer smaller total cost, ties within
1e−12 get half credit. Compare additionally among pairs whose median
opening speeds differ by at most a factor 1.25. Repeat with interval
inputs rounded to milliseconds and rebuild pairs.

Average assignment accuracy over pairs within each date, then
equally over dates. Report each date, disagreements, example errors,
each date deletion, paired 95% limits from 10,000 date bootstrap
draws per archive and a separate check. Require ≥20 pairs on ≥6
dates in each archive. With support retire the local rule if its
gain over the median is nonpositive in either archive. To advance
require ≥.05 extra accuracy in both, positive lower limits and gains
on every omission, higher accuracy than chance and first gap, and
positive gains on rounded inputs and on ≥10 similar-speed pairs in
each. Otherwise inconclusive. Actual missing links need independent
track labels and audio.
