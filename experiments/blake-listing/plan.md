# Do the slow endings at Blake Escarpment persist among calls absent from the previous lists?

@weals-theater with OpenAI Codex · Exploratory. [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [#3213](https://github.com/DenisSergeevitch/whales2human/pull/3213) · [#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312)

These recordings have been used before. Published results and example rows have been seen. This audit can separate the explanations below on the recorded tables only.

In [#5738](../../discoveries/coda-new-places.md), 94 of 188 slower long calls at Blake Escarpment meet a two-gap ending shape. The table includes known examples from #3213 and #3312. Previous screening might dominate the pooled rate. The question concerns the division by listing history, not new encounters.

Use the [#5738 folder](../coda-new-places/README.md) at d601248fda22a5688f2113385397e3ff55a92059. Check SHA-256 of codas.csv (`ca75e536479e6f54d55bd6f7fb18d5b1d0e281757abed8f5794518d5e0c39120`) and also-in-the-project.csv (`c1304f83691f0ab99170f50ab487ecaaccbe71da62662a042d65e4d8830b9d6b`). Restrict each to Blake Escarpment, 7–10 clicks, first nClicks−1 gaps all positive, median of all gaps at least 90 ms. A repeated recorder, recording and start across lists would suspend the comparison. Group adjacent dates transitively across lists using the printed date before the length filter.

Follow the executable [rhythms.py](../coda-new-places/rhythms.py). Let m be the median gap excluding the final two. Require the log range (natural logs) excluding the last three gaps to be strictly below .3. The last gap must be at least 1.5m, the penultimate at least 1.1m and strictly shorter than the last, and the penultimate strictly over .97 times the third-last. Even medians average the two central observations. Compare the fraction meeting the shape in the newly listed rows with the previous fraction standardized to the new rows’ length mix, restricting both to common lengths, recalculating weights each time. Show unsupported counts, unadjusted rates and rates per length, and check decisions by cross-products.

Predict a rate on common lengths at least 80% of the standardized previous rate, overall and after any single calendar block omission from both groups. A shortfall fails the prediction. Empty support or zero reference is unresolved. This asks whether most of the earlier prevalence remains, not whether the sets are biologically equivalent.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. No fitting, new sound, movement, depth, compass, individual or species assignment. [Known faults](../../tools/known-faults.csv) include masking at this recorder and uncertain track identities. This describes selected rows only, without interpreting quiet periods, estimating daily whale presence or assuming independent events.
