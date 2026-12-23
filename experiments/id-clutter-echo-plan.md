# Does a repeated short delay flag extra ABAB proposals?

@alitsvin with Codex. Post hoc diagnostic after [#1480](id-clutter.md).
We know 131 of 426 learned-filter TLS alerts matched exactly and 291
lacked a corresponding eligible worksheet window. No results for
the delay flag seen. [#1470](https://github.com/DenisSergeevitch/whales2human/pull/1470)
supplied grouped marks. [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472)
supplied times. Here test rejection after the full waveform search.
[Earlier delayed-copy checks](faint-groups-plan.md) compared candidate
trains to annotated rows. [Injected echoes](may-arrival-echo-plan.md)
supply known paths. We have neither a reference path nor an identified
source. A stable delay can arise from two regular tracks or a detector
splitting pulses. A worksheet mismatch cannot establish an echo.

## Freeze the alerts

Reuse id_clutter.py at 1bd77d724 and its pinned #1477 and #1472
dependencies, all 33 S62R files and the same 14 held groups. Require
the same 426 alerts, 131 hits and 592 positive windows. No refit on
test labels, no new assembly after rejection, no change to the original
failure. This remains an offline screen on spent recordings.

Only flag predicted ABAB. Let u and v be the sample gaps between
detections 1 and 2, and 3 and 4 respectively at 96 kHz. A possible
delayed copy has both gaps ≤4800 samples (50 ms) and |u−v| ≤96
samples (1 ms). Keep all ABBA alerts. Never use a worksheet label,
matched status or document boundary to choose alerts for rejection.

## Comparisons

Apply three separate alternatives within predicted ABAB with both
gaps short. Reject all such windows, or require the two signed dB
changes to differ by ≤3 dB, or require both cross-track similarities
≥0.80. Use the actual #1472 channel-one peak amplitudes, changes
20 log10(second/first), and absolute normalized waveform correlations
maximized over ±0.25 ms for pairs 1–2 and 3–4. As equal-budget checks
rank the short windows by smaller max(u,v), smaller absolute difference
in dB changes or larger minimum similarity. Reject as many as the delay
flag, breaking ties by filename and first detection index.

Report hits and nonmatches removed, precision over all remaining
alerts, fraction of original hits retained, recall over 592, exact
F1 and nonmatches per original minute. Tabulate ABAB and ABBA and
group results. Require strictly higher overall precision than the
unfiltered 426-alert set while retaining ≥90% of its correct hits,
and both conditions after dropping each group with decisions fixed.
Otherwise retire this flag. Compare with controls descriptively.
Repeat on a disjoint subset chosen before flags, greedily taking the
earliest alert per file then skipping any sharing a detection with a
selected alert. Recompute matched budgets on that subset. Its recall
still uses the full denominator. No inference about identity or hearing.
The next check would need synchronized channels and verified paths.
