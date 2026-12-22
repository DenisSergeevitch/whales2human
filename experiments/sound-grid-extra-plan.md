# Can later pulses explain the rounding result?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [original plan](sound-grid-plan.md) produced 374 energy trains
on 20 May, zero at −17 ms but 136 at +17 ms. On 23 May the counts
were 117, zero and one. There were 20 rounded later matches, none
at native samples. This asymmetry suggests alternate arrivals could
affect timing. Do not change the primary comparison or identify a
particular propagation path from timing alone.

On the same retained rows, search the *energy* peaks for additional
complete trains at every integer offset from 3 through 25 ms in
both directions. Require the same 1 ms matching gate, same 1 ms
spacing rule and full common support. Report offset counts without
selecting a new threshold. Count zero-offset and +17 ms joint
matches, and for those compare median peak energies within trains.
Measure exact and rounded later labels on the two sets of picks for
these joint cases. Check waveform clipping within ±7 samples of
each chosen energy peak (either PCM rail).

Exclude any zero-offset train with a complete alternative anywhere
in this range, then exclude clipped picks. Expect both rounding
procedures still to add at least one percentage point on each date
with 30 surviving rows. Failure on either supported date retires
robustness to these additional screens. Require two supported dates
to describe both. Repeat with both pickers on common rows after the
same energy exclusions. Compare against both side shifts in a
second implementation. This screen cannot exclude partial echoes,
unmarked clicks, or arrivals at other offsets.
