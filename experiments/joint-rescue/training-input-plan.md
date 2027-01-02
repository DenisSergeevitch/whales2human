# Which operation can change the synthetic T waveforms?

2027-01-02 · T-4992, [issue #4995](https://github.com/DenisSergeevitch/whales2human/issues/4995).
@691354-sudo with OpenAI Codex. Local plan before runs, after reading the
[WSL2](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8216339872)
and [Mac](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8288493008)
fingerprints. These are the same artificial training examples as
[the dispatch comparison](dispatch.md). No field encounters or new test set.
That comparison changed feature computation. Here the question is whether
a change *before* feature extraction can reproduce the published difference
and whether this alone is enough to change either fitted alert mask.

Use main at 162d399, legacy.py identical to 595629e. First check the native
Mac waveform digest on mode 0, pairs 0..1499. Keep each pair in background,
target order as contiguous little-endian float32 with no headers, SHA-256
first 16 hex digits. Check the same for all nine modes. Recount the
published totals separately with recount.py. Use only synthetic T.

Leading candidate is the float32 standard normal draw in legacy.scene.
Test the rare tail calculation (log1pf, then multiplication, then addition)
and the acceptance arithmetic (fused versus separate operations). Try the
local math, double evaluation rounded to float and a documented Linux
log1pf evaluation. Keep the underlying random words and later draws fixed.
Other possibilities include differences in the filter and trigonometric
paths. Compare alternative outputs on identical input, including a native
control. Report failures, first differing stage and any follow-up changes.
Exact agreement with all nine WSL2 prefixes is the standard for reproducing
the waveform result. A local change alone does not identify a remote build.

If any alternative changes T, hold the Mac feature path and fit fixed in
method. Use the original run.py blocks of 40 pairs, final 20, and compare
all 27000 rows and 12 columns, reporting raw and nearest-integer input
agreement with the published references. Fit the original model.train on
each matrix. For S and X separately count changed training alerts at >=0.5
for the two models evaluating the same native matrix, plus scoring-only
and simultaneous changes. Report both directions, including zeros. No
selection of a cutoff, no alert accuracy estimate on training examples.
Changes to a training mask cannot by themselves explain field or panel rates.

## Localizing the intervention, after the search

An independent agent scanned the normal sampler with two arithmetic
paths and found one separating draw in mode 5, pair 458, normal index
12365 (zero-based). It already saw a match of the 12 integer columns.
This is a post hoc witness. Before checking the fits, replay that
one proposal from the two actual random words, checking the numerical
comparison by exact rational arithmetic. Continue the same stream
including its state after the requested noise block. Compare both
possible paths to the unmodified pair and rebuild just its block in
each case, leaving every other training row unchanged. Use the same
class labels and original model.train. Include S-or-X, the original
alert rule, as well as S and X separately. No test panels.

## Separate follow-up after the T comparison

The X training mask after changing this one decision matches the reference
prefix. Does this carry over to the already published synthetic panels?
The above T-only check is complete. Before looking at the effect there,
fix the two fits and use dispatch.features on unchanged local N and V
(mode 8, pairs 18000..22999, blocks of ten). Compare dispatch.decisions
at the original cutoff against dispatch.MASK for both detectors. Report
losses and gains for S, X and their union, background alerts and target
misses. Reference totals are known. This is diagnostic replay, with no
new evaluation data, model selection or specialist tuning.

## Joint diagnostic after the panel replay

The separate path gave the same four union counts as dispatch B and
matched X. Test the specific B-to-A change already reported in
[cross.txt](cross.txt), adding 2^-21 to column 3 of row 26719. Include
the published negative control, adding 2^-22 at row 4576 instead. Use
each alone on both versions of T. No search for other rows or steps.
Keep N and V unchanged. Compare the S and X prefixes on T, N and V
and both union counts to the original Linux run. The two interventions
together should give all six prefixes if this account is sufficient
at decision level. Also compare the moved rows to their paired neighbor.
This is a post hoc test of sufficiency, not a reconstruction of Linux inputs.
