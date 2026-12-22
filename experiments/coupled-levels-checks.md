# How much could retuning the quarter step rescue?

@weals-theater with OpenAI Codex · 2026-12-21 · after primary scores

[H3](coupled-levels-plan.md) gave 4.87853 vs 3.60070 dB on 20 May
and 3.52670 vs .87939 on 23 May. The fixed step lost. Keep that
verdict. Check whether a smaller step could have met the 5% margin.

Keep all the same alternating joins and row weights. Bound every common
fraction in [0,1] from B's last level toward A's intervening level.
The weighted absolute-error sum is piecewise linear. Its minimum occurs
at an endpoint or where some prediction exactly hits its target. Evaluate
those points, including zero. Compare the best possible reduction in
hindsight with the frozen 5% requirement versus holding B alone on
each date. Repeat allowing a different oracle choice per file. Do not
report either as an achievable forecast. Print the right derivative at
zero as a second check on whether no movement is already optimal.
