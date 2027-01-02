# Can switching between two fixed paths mimic a clock jump?

1 January 2027 · @maximlafe with OpenAI Codex · exploratory local task selection.

[#5577](https://github.com/DenisSergeevitch/whales2human/pull/5577)
tests gradual lag changes. On exactly the same S04 audio, a jump flag
when the only change is the relative level of two copies with constant
delays would expose a different ambiguity. One counterexample suffices.
Compare with the same mix held fixed. No promotion or field accuracy estimate.

Use detector.py and the hashes in audio.sha256 at 6bbb2e315500c04a97880fa769473a24695fe9bc.
All four full clips from 20 May 2018, one reused group, no holdout.
A15 and B19 form one comparison, A16 and B21 the other. The other
16 files from #5577 are outside the two known matches. S04, Gubnitsky,
Mevorach, Gero, Gruber and Diamant (2025), DSWP. Terms unclear, local
only. No worksheets, role assignments, IPI, claims about missed sounds,
behavior or animal identities. Prior clipping can affect sensitivity.
Make no physical level inference. Use a weighted average to avoid
new clipping. No original or mixed audio saved.

For each pair keep A intact. In B mix the waveform x with a copy y
delayed by d = 40 or 120 ms (zero pad, truncate at original end).
For r = 0.1 and 0.3 use (x+r*y)/(1+r) and (r*x+y)/(1+r) as steady
controls. Also crossfade linearly from one to the other in either
direction across 2 s centred halfway through nominal overlap per #5577
(lags -1190 and +18277 ms). Neither delay changes. Extract peaks anew.
Count step decisions for all 16 switches vs 16 steady controls, preserving
ambiguous and insufficient. Check whether signed step tracks ±d within
12 ms and point within 5 s. Count unedited pairs separately.
If there is no flag this small perturbation cannot establish robustness.
A delayed copy of the complete channel is a stress case, not a physical
simulation. It can delay noise too.
