# Can the number of peaks alone beat counting the fitted voices?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

[T-2912](https://github.com/DenisSergeevitch/whales2human/pull/2912)
found two spans on 26/91 singles. Reuse all 273 known scenes from its
14 [S07](../../SOURCES.md#s07-wham-clips) / [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs)
clips. The previously published key and errors are known. No new
holdout. We want to know whether a count-only shortcut beats the
two-template decoder, including on mixtures with the same kind of
added echo as singles. Equal click budgets would separate file
multiplicity from simply adding more clicks.

Use the [locked file](https://github.com/eugeneasib/whales2human/blob/868a8824eb4ba0f5959a0738be966b65819bce5b/experiments/blind-replica-test/predictions.json)
and the exact T-2912 key regenerated at seed 4005338969. Verify both
digests. Retain the published filtered peaks (keep, in 48 kHz samples)
and two candidate spans (filtered). No refitting or rerunning peak
picking. At the end of the scene count non-null spans: 0, 1 or 2.
Zero is an abstention scored wrong. Truth is one for single, two for
echo and clean. Count only. A wrong identity with the right number
earns credit. Templates included the actual first pulses.

Primary panel: all 91 echo and 91 single, paired by the two input
files including the decoy. In turn set aside each pair. Train only on
echo/single scenes sharing **neither file** with that pair, 66 of each.
Predict two when retained peak count is at least k, else one. Choose
the integer k from zero to training maximum plus one maximizing
correct training counts, largest k on ties. No waveforms or duration.
Use the same threshold for that pair's clean scene as a diagnostic.
Compare correct totals (balanced classes), false splits on singles,
collapses on doubles, paired gains and losses vs spans. Require strict
peak advantage pooled and when deleting every one file's pairs from
the completed predictions, no refitting on omission. Otherwise reject
a stable win. Print per-k breakdown and error IDs. Constant one or
constant two scores 91/182.

To check what the shortcut misses, within each observed keep count
compare every echo with every single of that count from disjoint
file pairs. Score the span count as a ranking (one for echo higher,
half for tie, zero for lower). Pool comparisons and report support
by count. Peak count ties by construction. This secondary comparison
uses repeated examples, not independent trials. No file pair is
evidence of a known number of whales, dates or speakers. Unknown
recording overlap remains even when file IDs differ.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
