## May 2018 · Can simultaneous acoustic contrast switch?

[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings), 20 May only.
One reused date. Do not use any ensuing response window or publish audio.
The planned primary result is a reversal by >=6 dB in opposite directions
on two matched codas with explicit nonwearer credit at both sensors, all
six first-three click windows supported and unclipped on each coda, both
from the same clip pair. Require both directions within that pair to
avoid unknown changes between sessions. A failed gate leaves the
biological question open. A success would still need evidence for a
common A, worn and synchronized tags, two identified noncallers and a
local source check. Do not assume one whale from a shared numeral.

1. Reproduce the 22 links of #202 as a retrospective acoustic roster only.
   Use the 14 pinned files in [the May manifest](../sensor-shape.sha256).
   Match each sw140a {2,3,15,16} with each sw140b {19,21,26}, Sheet1,
   size ≥4, increasing times from column E equal in count to size, equal
   count with every corresponding interval within 2 ms, unique on both
   sides within the file pair. At least three *other* links and absolute
   onset lag within 15 ms of their median lag. Repeat adding ±1 second
   to the median. Classify labels on those linked rows only. Count both
   outside (explicit 0/0), single, double and blank. No analysis of any
   subsequent starts. Full-row linkage is retrospective conditioning.
2. Mono FLAC 60 kHz PCM16. For first 3 marked clicks, round t×60000 to
   nearest sample, ties even. Extract [−180 ms,+3 ms) relative to each.
   In each 3 ms signal block [−1.5,+1.5) relative to the mark and each
   complete 3 ms block from −180 to −21 ms (53 blocks) **relative to
   click one** for the background, subtract the mean of that block.
   Power is mean square. No filtering, future-dependent gains or picking
   maxima in the primary metric. For a coda, Q = 10 log10(median signal
   power / median background power), in dB. Require a positive denominator
   and every single click >=6 dB above that same background. Flag and
   exclude a link if either side has a sample <=−32767 or >=32767 on
   any signal block or in the background. Report broader rail screening
   at |x|>=32000. Report Q_a−Q_b. Also measure noise alone, expressed only
   as digital level, not calibrated sound pressure. Opposite advantages
   require at least +6 and at most −6 dB. Compute the same contrasts on
   all links (instrument diagnostic only), including rail flags and losses.
3. Predeclared stress checks: shift all signal blocks only by −30 ms with
   unchanged denominator as a negative control. Repeat with signal length
   1 ms and 5 ms centred on the mark, and the original 3 ms with centres
   moved by −1 ms and +1 ms. Restrict reads to short excerpts or a
   memory buffer, never catalogue subsequent starts. Report whether the
   same side passes all five true checks. Tally which receiver dominates
   by signal alone and by background alone including direction switches
   across events, each difference at 6 dB. Raw digital level is sensitive
   to device gain. Q is a local recorded-energy contrast only. A copy,
   second source, internal pulse, a delayed path or a transient can bias Q.
