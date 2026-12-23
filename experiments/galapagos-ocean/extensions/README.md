# Additional Pacific and Dominica context

**These tables were assembled after scoring GAL-SST.** The [original study](../), [results](../results/), [failed prediction](../../../theories/failed/galapagos-sst.md) and [first context release](../context/) are frozen. None of their scripts reads this directory. No model was refitted and no new hypothesis was tested.

Start with [Pacific coverage](pacific/coverage.csv) to locate usable region, year and clan combinations, or [Dominica deployments](dominica/deployments.csv) to see how many observations have both noise and movement data. The two oceans have different archives, measurement units and sampling designs. They have no shared event key.

[Source credits, versions and terms](SOURCES.md) · [Pacific methods and dictionary](PACIFIC.md) · [Dominica methods and dictionary](DOMINICA.md)

## What is new

- **Galápagos.** [122 recording dates](pacific/galapagos.csv) include the original 103, 18 additional dates with 306 codas without a clan label and 54 codas from 28 February 1978 before the SST series. Exact photo dates rise from 75 to 88, and dates with a selected social unit from 28 to 36. The 1989 [unit comparisons](pacific/unit_pairs.csv) now include six pairs with disjoint recorded labels. All six lack a clan assignment on one side. They cannot answer the original within-clan question.
- **Other Pacific regions.** [134 region-days](pacific/pacific.csv) across 22 other regions include 12,866 codas with a clan and 376 without one. Only two new groups, Kumano 2007 and Ogasawara 2008, meet the original sample-size rules. Their [25 pairs](pacific/japan_pairs.csv) reuse 11 days and each group has just one reported position. All 25 pairs fall outside the [combinations of distance and elapsed time observed in Galápagos](PACIFIC.md#why-the-japan-comparison-requires-extrapolation).
- **Dominica.** Of [3,840 dialogue annotations](dominica/dialogue_context.csv), 1,083 have exact focal matches to published shipping-noise labels. Of those, 1,058 also have [wearer movement estimates](dominica/dialogue_motion.csv). Only eight [recording segments](dominica/recordings.csv) on five dates include both noise labels. The [3,933 retagged annotations](dominica/retag_context.csv) and [8,719 historical codas](dominica/historical_recordings.csv) overlap this sample. Their counts cannot be added.

Noise was studied by Diamant and colleagues. The contribution here is a reproducible way to link records, inspect repeated observations, check available contrasts and separate uncertain matches. Nothing here establishes a topic, intention, listener response or a causal effect of shipping.

## Reproduce

Run from the root of a full checkout. The offline checks use the Python standard library and read the earlier GAL-SST files and the existing W02 dive-event table.

```sh
X=experiments/galapagos-ocean/extensions
python3 -I "$X/test_extensions.py"
```

For the data build we used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, openpyxl 3.1.5 and curl with HTTPS support. In an activated virtual environment with write access to its site-packages, set up the dependencies and choose a dedicated cache **outside** the checkout.

```sh
python3 -m pip install numpy==2.3.5 scipy==1.17.0 openpyxl==3.1.5
X=experiments/galapagos-ocean/extensions
C="$HOME/whales2human-inputs/T-686-extensions"
```

For just the event-level noise links, this command downloads four files and avoids the large tag deposit. It writes `dialogue_noise.csv`, `retag_noise.csv` and `historical_links.csv` in `$C/local/`. Source row numbers include the header as row 1. See the [join rules](DOMINICA.md#matching-rules) before using labels.

```sh
python3 -I "$X/rebuild.py" "$C" --domain noise --fetch
```

For the full release, allow about 1.1 GiB for the cache plus temporary space. These two commands verify all 14 published CSVs against reconstructions. The second also writes local dialogue and retag joins with movement and the historical crosswalk. Original audio, names, exact positions and source archives are excluded from Git. Keep the local files subject to the source terms.

```sh
python3 -I "$X/rebuild.py" "$C" --domain pacific --fetch --check
python3 -I "$X/rebuild.py" "$C" --domain dominica --fetch --check --export
python3 -I "$X/rebuild.py" "$C" --check
```

The last command checks both domains offline after the cache is populated. Without `--check`, a full or single-domain run writes derived files and output manifests in this directory. The noise-only option always writes to the external cache. [Collection](collect.py), [tag retrieval](tags.py) and [rebuild](rebuild.py) stop on mismatched hashes. Retry interrupted transfers with the same cache. If a provider revises an input, retain the pinned version and document any new version separately.

[Input hashes](inputs.sha256) cover 791 files and [tag hashes](tags.sha256) cover 23 uncompressed MAT files. The [Pacific](pacific/outputs.sha256) and [Dominica](dominica/outputs.sha256) manifests cover the released CSVs. UTF-8, LF, ISO dates, up to five decimal places for computed floats. A blank is missing, unassessed or inapplicable. Explicit zeros have a defined denominator.

Prepared 21 December 2026 for [T-686](https://github.com/DenisSergeevitch/whales2human/pull/686) by @yes-i-like-pina-coladas with Codex. Codex retrieved data, wrote and ran the joins and checks, and drafted the notes. These checks cover computation and consistency. Independent biological validation is still needed.
