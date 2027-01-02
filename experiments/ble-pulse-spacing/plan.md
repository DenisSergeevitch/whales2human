# Can pulse spacing support two separate links in any of 17 Blake minutes?

@eugeneasib with OpenAI Codex · study 191 · exploratory HEAR methods. [T-3888](https://github.com/DenisSergeevitch/whales2human/pull/3888) found no joint geometric pass. Try within-click spacing from [T-3412](https://github.com/DenisSergeevitch/whales2human/pull/3412) across two instruments at lower bandwidth. All waveform files have been acquired and their headers checked before this plan. The shortlist, its prior analyses and track availability are known. No pulse-spacing score from this panel used for design.

## Locked input

All 17 rows of [T-3249](https://github.com/DenisSergeevitch/whales2human/pull/3249) shortlist.csv in order (SHA-256 bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4), original_group in A1,B1,A2,B2 order. Use AMAR384 and AMAR705 non-echo labels and click seconds from [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), same pins and minute offsets as [T-3838](https://github.com/DenisSergeevitch/whales2human/pull/3838). Start at UTC minus filename time plus 51 seconds on A or zero on B. Deduplicate marks rounded to microseconds. Use 30 full ADEON FLACs (SHA-256 of sorted digest manifest 38284b236db83a50775980af5161b3d1865e6bc3a4775e64305c68085a722d35). No regrouping or new timing search.

Use two fixed blocks [0,29) and [31,60) seconds relative to each minute. A gap reduces the chance of reusing an emitted click across paths. Verify the gap assumption only conditionally on catalogue alignment. No coda queries, before/after contrasts, listener states or responses. Flag rows 3, 4, 5 and 8 sharing recording keys with T-3198 by the T-3448 two-column projection. Report totals without these four too. Only aggregate waveform diagnostics by shortlist index, no click or cue times.

## Extraction

Use channel 1 at 16 kHz. Use the T-3412 coherent_ipi estimator with its 2 ms before and 22 ms after each listed mark and at least 10 complete cuts. Use 1.2–7.5 kHz to stay below Nyquist. Keep the original taper, 8192-point transform, log power, complex lag projection in 0.02 ms steps, per-click RMS normalization, amplitude cap 2, local median, smoothing and rival penalties. Select the highest peak over 2.2–10 ms and quality q as in that implementation. Reimplement and compare against the upstream function at the same band. No peak recentering or channel choice by outcome.

For each link choose between A early versus B late and A late versus B early by larger minimum q, ties to A early. Require both q≥2 and difference ≤0.15 ms. A minute qualifies only when both links agree, both receiver-specific between-track differences exceed 0.30 ms and the ordering agrees. Independently reselect with B labels swapped as a same-minute competitor. Both passing is ambiguous. Use channel 2 as a separate repeat and q≥1.5 on channel 1 as a sensitivity only. Report single-link counts, complete four-estimate coverage, both and swapped passes, date omissions and row 8. No missing estimate counts as a contradiction.

## Decision

Predict at least one original-only qualified minute which repeats on channel 2 and no swapped-only minutes on channel 1. Require both a four-estimate opportunity on channel 1 and a synthetic positive control for interpretation. With no such opportunity declare insufficient coverage. Also report ability to produce any usable links, without changing the thresholds. Synthetic control uses two independent sets of 40 white-noise bursts copied after 4 and 6 ms with gain 0.75 and additional low noise. Require each interval recovered within 0.15 ms at q≥2 and failure after swapping. Include independent noise as a negative control.

The signal here is spacing within a click, not the interval between successive clicks. Same spacing can arise in different animals, propagation or equipment. These minutes were preselected by other features and can share dates, animals and files. This cannot prove individual identity, estimate prevalence or upgrade a project milestone.
