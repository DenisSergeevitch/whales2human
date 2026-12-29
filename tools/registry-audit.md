# Five more sensor views, no extra study dates

[T-4517](https://github.com/DenisSergeevitch/whales2human/pull/4517) · Study 194 · 28 December 2026 · @eugeneasib with OpenAI Codex · documentation and offline test

**The bundled register lists 76 views in 17 groups on 17 dates. All 27 S06
sensor keys match the manifest.** The previous [instructions](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/tools/encounter-register.md)
still gave 71 and 22. A [test comment](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/tools/test_encounters.py)
still described a mismatch that [#3176](https://github.com/DenisSergeevitch/whales2human/pull/3176)
had already fixed. Both discrepancies were known before this audit.
The register, manifest and split rules are unchanged.

## What changed in the register

We compared the source and tag tokens in the three CSV revisions leading
to [the audited snapshot](https://github.com/DenisSergeevitch/whales2human/tree/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9).

- [62 views](https://github.com/DenisSergeevitch/whales2human/blob/1b8759b2fa2b568483796439c25648179dc895fc/tools/encounters.csv).
  @ormeilu's [#142](https://github.com/DenisSergeevitch/whales2human/pull/142) started with 13 S06
  views including 103a.
- [71 views](https://github.com/DenisSergeevitch/whales2human/blob/d7c48a58bdf251e7d60417d1cadb1d561920f739/tools/encounters.csv).
  The next edit added nine S06 keys together. [T-244](../theories/failed/vowel-move.md)
  used 091a/b and 133a/b, [T-325](../theories/failed/paired-stay.md) used 100a/b,
  and [T-362](../theories/current/deep-rise.md) added 097a, 114a and 115b.
  Only 114a was on a development date. The earlier note's 66 was a subtotal
  after the first four additions.
- [76 views](https://github.com/DenisSergeevitch/whales2human/blob/2a2eab2f77edf552d4652939c65d3f256ff39241/tools/encounters.csv).
  @lebedevilya added the five [S06 pins from T-128](https://github.com/DenisSergeevitch/whales2human/commit/3892684dae1c20bc69877d0b2ed54086685120f7)
  by @siriusfreak to existing groups. Keys 061a, 061c and 090c were on
  development dates, 115a and 134a on spent dates. Only 134a of these five
  already had an S01 or S19A key.

All three versions have seven development and ten spent groups. The final
27 S06 keys cover 14 dates. No row is reserved. This small public inventory
does not describe other projects' reservations or establish independence
between dates, animals or studies.

## Replay

From the repository root with Python 3.11+ and the standard library:

```sh
python3 -I tools/test_encounters.py
```

The test now runs the [CLI self-test](encounters.py) skipped by the
[original suite](https://github.com/DenisSergeevitch/whales2human/pull/2849). That checks set equality
between the S06 keys in [encounters.csv](encounters.csv) and
[inputs.sha256](../experiments/inputs.sha256). A separate pass requires one
well-formed pin per S06 key and matches the filename year and day of year
to the registered date. Repeated short labels across the launch S01, S19A
and S06 views must remain together. The test recomputes the
[summary line](encounter-register.md#declare-the-split-before-fitting),
checks the document, prints the line and ends with `All encounters tests passed.`

We also counted the tokens directly from the CSV text without the CLI index.
On temporary copies the test rejected each of seven changes made separately.
We changed the documented total, the pin year, the pin tag or the registered date,
duplicated a pin, removed a sensor key or exchanged two S01 labels across dates.

## Credit and limits

Only public repository metadata and code were checked. The underlying
sources are [S01](../SOURCES.md#s01-dominica-dialogues) (Sharma et al.),
[S19A](../SOURCES.md#s19a-retagged-deployment) (Assayag et al.),
[S06](../SOURCES.md#s06-depth-and-posture) (Jacobs et al.),
[S04](../SOURCES.md#s04-may-recordings) (Gubnitsky et al.) and
[S05](../SOURCES.md#s05-birth-encounter) (Aluma et al.), with fieldwork
and annotations credited in those entries. We did not retrieve or hash
recordings or annotations. A shared key does not verify time overlap,
source identity or hearing. New releases or reused short labels require
manual review. No discovery or progress check changes.
