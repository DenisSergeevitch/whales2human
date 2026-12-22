# Run of T-208's plan: diagnostics behind the result page

Printed by `own_tag_reply.py --diagnostics`, a mode added after the F04 test to print step-1 facts the result page uses but `--step1` does not show. It does no reply timing. The offset scan was first run, uncommitted, after step 1 and before any reply timing, as recorded in [own-tag-reply-run.md](own-tag-reply-run.md). The F04 step-1 lines that this mode repeats are left out here.

```text
run (frozen plan)
-- offset scan: rows with the same click count (>= 4) and every gap within 1 ms, at any offset
   sw106a/sw106b: 0 pairs
   sw114a/sw114b: 0 pairs
   sw119a/sw119b: 69 pairs; densest 3 s window holds 69, starting -0.173 s from the TagOnTime nominal
   sw078a/sw078b: 0 pairs
   sw078a/sw078c: 9 pairs; densest 3 s window holds 9, starting 3599.114 s from the TagOnTime nominal
   sw078b/sw078c: 4 pairs; densest 3 s window holds 4, starting -59.616 s from the TagOnTime nominal
   sw090a/sw090b: 169 pairs; densest 3 s window holds 169, starting -3599.806 s from the TagOnTime nominal
   sw091a/sw091b: 60 pairs; densest 3 s window holds 57, starting 9.755 s from the TagOnTime nominal
   sw100a/sw100b: 1 pairs; densest 3 s window holds 1, starting -7296.337 s from the TagOnTime nominal
   sw133a/sw133b: 9 pairs; densest 3 s window holds 9, starting at -109.377 s (no TagOnTime)
-- sw091a/sw091b: anchor travel times (ms) 0.10 0.10 0.15 0.15 0.15 0.20 0.20 0.25 0.30 0.30 0.35 0.40 0.40 0.40 0.65 2.15 2.30 2.30 2.40 2.45 2.50 2.55 2.60
   depth difference at the 49 fixes: median 2.067 m, max 2.783 m
   third-whale matches outside the travel bound: 2 of 2
   table check sw091a: 119 of 119 rows paired; unpaired: none
   table check sw091b: 126 of 128 rows paired; unpaired: sw091b004_27401 TsTo 27418.3065 nClicks 10, sw091b004_27401 TsTo 27418.3861 nClicks 10
```
