# Do near copies fail the same way?

2 January 2027 · Same previously inspected shapes after the first grid.
No new independent observations. Leave the 0.75 threshold unchanged.
Ordinary B survived in 47/48 S04-shaped trials. Exact copies vetoed
true repetition as well as replay. A very weak predecessor went unseen.

For each of 48 templates in replay.shapes, build the inverted B case
as before at 80 ms. Use each of four first arrival gain factors
1, .30, .10, .03. Compare raw copies with a 3-tap smoothing kernel
[.25,.5,.25] and with a short two-path smear formed by adding 0.8
times the same shape delayed four samples. Pad zero, crop to 61 samples,
normalize each changed shape to 0.4 absolute peak. Align the first
arrival to A and the delayed one to B exactly as in the artificial
replay. Count every surviving B site as an incorrect second source
under this constructed truth. Retain all other decisions. Same noise per
draw as before. No attempt to model actual reflection probabilities.

Separately use the next shape (cyclic within the same 12 from a clip)
as the second independent emission at B, without inversion. Same four
first gain factors. These are nonidentical snippets. No claim about
the identities or acoustic class of their original sources. Count
wrong vetoes as well as abstentions due to waveform mismatch. The same
geometry and noise are reused across conditions. No threshold selection.
