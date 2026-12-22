# Can spectral shape restore three click positions on another receiver?

@weals-theater with OpenAI Codex · exploratory measurement check

In an earlier 50-question screen, 4 ms of stereo sound in [WhAM S07](../SOURCES.md#s07-wham-clips)
matched the order of the first three [S182C](../SOURCES.md#s182c-click-spectra)
spectra in 20/22 selected groups on sw061b (2 March 2015), versus 5/22 by
energy. **The [indexing procedure](recipient/spectra.py) itself used spectra.**
That comparison cannot independently establish receiver transfer. The known
+12 ms control still matched 11/22. [#628](https://github.com/DenisSergeevitch/whales2human/pull/628)
tested peak spacing, [#603](https://github.com/DenisSergeevitch/whales2human/pull/603)
tested pulse delays and [#752](https://github.com/DenisSergeevitch/whales2human/pull/752)
targets recorder identity. Here the alternatives are all six within-coda orders.

* Use another day and two receivers, [S04](../SOURCES.md#s04-may-recordings)
  on 20 May 2018, with the [seven recorded excerpts](sensor-shape.sha256)
  and timing-only links of [#202](https://github.com/DenisSergeevitch/whales2human/pull/202).
  Equal lengths ≥4, all interval differences ≤2 ms, globally one-to-one,
  ≥4 unique links per file pair and start offset within 15 ms of the median
  of the other links. Keep all role combinations. Require full audio windows
  for the first three marks at both offsets. No spectral or level link selection.
  This reused encounter is independent of the pilot. It cannot identify an
  emitter, rule out echoes, or provide a second independent replication.
* At each receiver take 4 ms from each marked onset, 60 kHz mono, rectangular
  window, zero-pad to 256, power bins from 2 to 16 kHz. Use the pilot's
  frequency spacing. Minimize total cosine distance across the six permutations
  of the other receiver's first three spectra. Test exact index order with
  split ties. Compare to ranking the same three band energies, chance 1/6,
  and shifting both starts +12 ms. Check for an effect of shared interference
  by dropping links with competing marks within 5 ms of any opening click.
* Show each file pair and all misses. Verify the spectra and assignment
  independently. Require ≥12 complete paired codas in ≥2 file pairs.
  Otherwise inconclusive. Retire the transfer rule if exact score fails
  to beat any of the three rivals. Keep unresolved unless the gains survive
  removing each file pair and the interference check. One date supports at
  most a technical candidate. No biological inference from matching spectra.
