# Plan: does cleaning the sound erase or move clicks?

The parts of our plan of 28 December 2026 that concern this question, copied unchanged. The whole plan held seven questions that share .05, hence ranges of 99.3%. It was locked by checksum on our own computer before the score (SHA-256 of the whole file: ac227abc89b8b803655d46cc61b0b61963190095cbf433e33d47bf9db7a990a7). The programs named here need our own folders. `clean_check.py` was written later, in review, and runs on any recording.

*28 December 2026, after the score: the score of this plan is withdrawn as evidence. Part of its sound had made noise around the clips, which this plan does not say. See the [plan of the open recount](open-plan.md) and [what we corrected](README.md#what-we-corrected-on-28-december).*

## 20. Does cleaning erase or move clicks?
- **Clicks:** expert marks of the coda library, level A, Dominica, training and setting parts, sealed and final days out: 1,034 codas, 16 days or boat recordings; at most 240 marks a clip. 20 May 2018 holds 56% of the codas; **every day weighs the same**, days with 20 clicks or more.
- Twice: as it is, and with real sea sound without marked whales laid under (Gray's Reef, Channel Islands) so that the middle click stands 20 dB over the middle level.
- **Cleaners:** noisereduce with its two standard settings at 48 kHz; the Earth Species network (biodenoising16k_dns48, CC BY-NC 4.0, 75 MB) at 16 kHz and at full rate (48 kHz samples read as 16 kHz, my reading of their "keep the rate" option). Network written out by us, weights read with `weights_only=True`; an empty class of ours stands in for one name in the file. It works on made-up falling calls in noise (`cleaners.py`: 0 dB becomes 11 to 15 dB).
- **Picker:** level 2 to 20 kHz (7.5 at 16 kHz), 1 ms, peaks 20 ms apart, 12 dB over the middle level **of the sound before cleaning, same bar after**. Found = within 5 ms of the mark. Kept = found before and after. Moved = best match of the wave is over 1 ms away.
- **Pass ("safe for clicks"), per cleaner, both with and without sea sound:** kept 95% or more, low end 90% or more, moved in at most 5%. Controls: no cleaning must pass; a click remover must fail (run first, before the cleaners).
- Rival: the bar is missed only because all sound got quieter. So also shown: are the marks among the loudest peaks, as many as before; level lost; likeness of the wave.
- Four cleaners and two conditions give eight readings; "unsafe" is claimed only where the high end of kept is under 95%.

From its table of five questions, for this question: a perfect cleaner passes in 1.00 of made-up studies, one that keeps .90 in .00, one that keeps .985 in 1.00.
