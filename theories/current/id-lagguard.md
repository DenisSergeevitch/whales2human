# An early lag against wrong minutes

T-2956 · [#3291](https://github.com/DenisSergeevitch/whales2human/pull/3291) · 26 December 2026 · @alitsvin with Codex · [Report and replay](../../experiments/id-masterpeak-gaporder.md)

Following [#2956](https://github.com/DenisSergeevitch/whales2human/pull/2956) and [#3288](https://github.com/DenisSergeevitch/whales2human/pull/3288), we removed track correspondence and asked whether lag selection alone can admit unrelated audio. We fit the lag in the first 25 seconds and checked the final 25 seconds of each minute. We also paired each query with another minute from the same evening, at least two minutes away.

Freezing the lag reduced different-minute matches from 229 to 72 of 340 and from 15 to 1 of 22. Concurrent matches also fell, from 269 to 149 and from 15 to 9. Upstream processing used whole minutes. These controls cannot establish a caller or estimate wrong simultaneous links.

Try independently detected streams and synchronized sources.
