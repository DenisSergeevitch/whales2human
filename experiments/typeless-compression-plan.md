# Which gap deserves an extra bit?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

[#962](https://github.com/DenisSergeevitch/whales2human/pull/962) found
that rounding can create interval repeats. Here ask whether moving one
bit of precision between positions improves recovery of a catalogue
label at the same storage cost. A gap can vary widely yet carry little
information about the label. The original annotations may use timing.
This is an archive experiment, with no listener, identified caller,
behavior, reception claim or model of a whale's perceptual resolution.

Use the familiar [S02 v2](../SOURCES.md#s02-pacific-codas) from Hersh
et al. and Pacific field teams, and the [S782M Mediterranean catalogue](../SOURCES.md#s782m-mediterranean-dialects)
from Hersh et al. and the Hellenic and Balearic teams, separately.
Check SHA-256. Earlier analyses and archive coverage are known.
No fresh encounter is reserved. Train through 1999 in S02 and through
2009 in S782M. Test on all subsequent years in the respective table.
Print every retained date. Keep entire dates together. Use supplied
type codes, 4–6 clicks, valid calendar dates agreeing with year, positive
gaps and known area. Require a known clan for S02. Keep both quality
flags and all units in S782M. Within date and count drop later rows
in file order strictly within 2 ms on every gap of a retained row.
Repeat retaining copies.

At each length admit forms with at least five calls on at least two
training dates. Abstain on other forms and on lengths with fewer than
three admitted forms. Report coverage. A shared decoder knows the
training means of each gap in each admitted form. Given a full call,
classify by nearest mean vector in squared Euclidean time, with equal
credit across exact ties. Never send a form label.

Store a two-bit length field and 4 bits per interval. At each length
pay a fixed header once for the table, large enough for uniform precision
or any ordered pair of distinct gaps gaining and losing a bit. For m
gaps this costs ceil(log2(1+m(m−1))) bits. Charge the same fixed field
to every rule. For b bits divide [0,640 ms) into 2^b equal bins,
round down to a bin, saturate larger values at the last bin and
reconstruct bin midpoints. Keep the decoder fixed across all rules.

Rank positions by the population variance of training form means divided
by the average within-form population variance plus 1 ms². Weight forms
equally. Give 5 bits to the top and 3 to the bottom, breaking equal
scores by earlier position first. Compare to 4 everywhere, the same
redistribution by overall call variance, and the exact mean accuracy
over all ordered transfers. Report uncompressed accuracy separately.

Average correct credit over calls within form and test date, then dates
within form, then forms within length and lengths equally. Report the
bottom half of training forms by call count within each length (round
down, code lexical on ties) separately. Require two scored lengths,
eight scored forms and five test dates per archive. Less is inconclusive.
Require at least one percentage point gain over each compressed control
in each archive, a positive gain on every single test-year omission
with fixed training, and no loss against uniform allocation among
rare forms. A failed supported comparison retires this allocation rule.
Give counterexamples, leave-year ranges and an independent calculation.
The panel was selected from a wider exploratory screen.
