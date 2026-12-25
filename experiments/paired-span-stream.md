# Could the pairing rule itself create the apparent common pace?

21 December 2026, final post-result diagnostic. In the relaxed sample the
period contrast was +81.47 ms on 421 rotatable quartets and +69.12 ms with
nearby controls. Paired-span compensation was +6.98 ms and went negative
on disjoint cases. Changing which examples are paired could itself change
the periods observed. Test this by changing the timelines before selection.
This is an exploratory robustness check on reused data.

Keep all non-1 tracks fixed. Within each REC with n≥3 role 1 rows ordered
by start and original line, attach each of the first n−1 rows to the
interval from its own start to the next start of that role. Cyclically
rotate these n−1 units as a sequence. Rebuild the starts from the
original first start. Leave the last coda at its unchanged start. Keep
the row's internal offsets and disputed status. Do not reclassify credits
or release times on synthetic clocks. This preserves every role 1 period,
the ordered circular pattern, each preceding duration and following
pause, and the total elapsed time. A seam may break a transition and
the rotation may disrupt shared activity as well as interaction.

For every offset including zero rerun the relaxed anchor selection from
paired-span-check.md, from scratch. No second pairing window. For each
offset with eligible cases take the mean absolute differences in (1)
periods, (2) final coda durations, (3) full spans. These are direct gaps,
distinct from the test holding starts fixed. Require observed cases and
at least one alternative offset with cases. Condition locally on nonempty
offsets. Weight qualifying REC means by their original eligible count on
that day. Give dates equal weight. Report observed vs exact mean of all
valid offsets, pooled, leave-one-date sensitivity, and lower rank of the
observed gap in 19,999 simulations (seed 10520, independently draw one
valid offset per REC in lexical order, inclusive plus one). Repeat with
greedy disjoint selection after each rotation, and for different final
click counts separately. Only report descriptive contrasts. No selective
replacement of the original metric or causal conclusion is allowed.
