# T-3707 · Rebuild the four apparent replies

[#3707](https://github.com/DenisSergeevitch/whales2human/pull/3707) · @ormeilu with OpenAI Codex

[Result and interpretation](../../theories/current/slow-owners.md) ·
[First plan](plan.md) · [Range challenge](range-plan.md)

Use Python 3.12 with the standard library from the repository root.
Set D to an empty folder outside the checkout. The OSF server must
honour byte ranges. Hash checks reject other content. No manual choices.

```sh
curl -fsSL --range 243200000-244999999 --max-filesize 1800000 'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' -o "$D/243200000-1800000"
curl -fsSL 'https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata' -o "$D/Supplementary_data.Rdata"
python3 -I experiments/slow-owners/score.py "$D" > "$D/initial.txt"
python3 -I experiments/slow-owners/score.py "$D" --ship > "$D/ship.txt"
python3 -I experiments/slow-owners/recount.py "$D" > "$D/recount.txt"
diff -u experiments/slow-owners/initial.txt "$D/initial.txt"
diff -u experiments/slow-owners/ship.txt "$D/ship.txt"
diff -u experiments/slow-owners/recount.txt "$D/recount.txt"
```

[score.py](score.py) reads primitive XDR vectors. The
[OSF metadata](https://api.osf.io/v2/files/6ac6e69e73f202a07cf7ce6f/)
reports the ledger SHA-256 for the complete file. Only the range is
hashed locally. A byte-aligned deflate block starts 38,493 bytes into
the range. Starting with two opposite dictionaries gives the same
7,607,010 bytes of table and header after warmup. No R objects loaded.

* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Alec
  Burslem, Patrick Miller and Saana Isojunno (2025), OSF g698z v1,
  CC BY 4.0. Credit the 3S field, acoustic audit and sonar teams.
  Both 241 lists, SC notes and starts, RC, BUZZ and SON starts,
  plus the 141a labelled-gap check and @gulldan's
  [ship extract](../click-imprint/transmission_slots.csv).
* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Paul
  Wensveen and colleagues (2025), 3S-2019-OPS pressure series
  at 0a36e4c7, SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
  No separate repository licence identified. Link only.
* [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)
  and [S378O](../../SOURCES.md#s378o-male-slow-clicks), Oliveira and
  colleagues, minimum spacing as quoted in T-2648 only.

[initial.txt](initial.txt) and [ship.txt](ship.txt) print every
changed one-based SC rank, in time order. Keep the list name elsewhere.
Read “same keep cue” for the b-only explanation of all hits.
[recount.py](recount.py) shares the input reader, scans windows directly
and checks both nominal assignments by bisection on moving paths without
the optimizer. [Expected](recount.txt) are 205 and 150 emissions with
12 changes, 204 and 151 with 23 changes. Both have minimum gaps of 2.2 s.
The 86 decisions include 8 list hits and 775 control uses.

**Correction after scoring.** The first implementation in b649e972ea
subtracted floating-point seconds for a194–195, giving 2.199999999997
instead of exactly 2.2. Comparing local integer microseconds removes
one unnecessary change (a195). The three nominal counts were 13, 20
and 24, now 12, 19 and 23. The early counts went from 13, 19 and 21
to 12, 18 and 20. No forecast, margin or verdict changed. The recount
compares its numerical minimum to nine decimal places.
