# T-3036 · Calls of sperm whales off Dominica, labelled as diving or not

**462 calls were measured as made on the way down, by a tag on the caller.** Another 29 are read from echoes. A further 204 are only our guess from rhythm and sound, and are kept apart. The same table holds 738 calls known not to be made going down, for comparison, and 1,481 calls whose direction is unknown.

2026-12-25 · data table, no new finding · @crimeacs · [#3120](https://github.com/DenisSergeevitch/whales2human/pull/3120) · [calls.csv](calls.csv) · [Check](check.py) · replaces [#3036](https://github.com/DenisSergeevitch/whales2human/pull/3036), see [what changed](#what-changed-after-review)

| `how` | Diving | Not diving | What it rests on |
| --- | ---: | ---: | --- |
| `tag` | **462** | 694 | Measured. Vertical speed of the wearer at the call ([retag_context.csv](../galapagos-ocean/extensions/dominica/retag_context.csv)) |
| `echo depth` | 29 | 44 | Read from surface echoes on tags of May 2018 by @ponikarovskii in [T-2054](../../theories/current/fast-call-deeper.md). That page is marked inconclusive |
| `rule` | 204 | none | **Guessed** from the call itself, see below. No depth is known |

An empty label means **not known**. It does not mean "not diving".

## What "diving" and "not diving" mean

One line for both kinds of measurement: **not diving = not sinking faster than 0.2 m/s**. That covers level, rising and slowly sinking whales.

- `tag`: diving is faster than 0.2 m/s at the call.
- `echo depth`: T-2054 gives the mean speed over up to the next minute and calls a caller deeper from 0.5 m/s. We label 0.5 m/s or more as diving and 0.2 m/s or less as not diving. **Three calls between the two, sinking at 0.22, 0.46 and 0.47 m/s, have no label.**
- The caller of an `echo depth` row is the tag wearer, `Focal` = 1 in the worksheet.

## Which rows to use

- **For a claim, use `tag`.** Add `echo depth` only as a separate group.
- **Never use `rule` rows to study rhythm, tempo or type.** Rhythm is what labelled them.
- The `rule` rows find candidates to listen to. The clips of S07 and S62R do not say who called.
- These are the recordings behind [W02](../../discoveries/dive.md) and [T-1947](../../theories/current/way-down.md), so they are not new evidence for either.

## The rule

A call gets the label when both hold: its first five clicks take less than 0.5 s, and at least 90% by our score of the 15 most similar tag calls, in rhythm and sound, were made going down (`chance`). The fast start is W02 of this project. The sound of the tag calls is the click spectra of Beguš, Sprouse, Leban, Silva and Gero ([S2B](../../SOURCES.md#s2b-click-spectra)), so every `chance` rests on their table.

- Tag calls with a fast start: 270 of 289 went down. 15 of the 19 others are FORK's.
- It misses much: 192 of 462 diving tag calls have no fast start.
- On 162 calls with a known direction that were scored from sound, the rule named 49 and all 49 went down. 61 calls went down. They come from one whale of S07 and three tags of 2018, a few occasions only.
- With click times from our call detector instead of the published marks, 51 of 51 calls with a chance of 90% or more went down. The detector was trained on part of these recordings.

A search for such calls in other seas with the same pattern failed. Our open [pull request 2847](https://github.com/DenisSergeevitch/whales2human/pull/2847) reports it.

## Columns

| Column | Meaning |
| --- | --- |
| `source` | Entry in [SOURCES.md](../../SOURCES.md): [S19A](../../SOURCES.md#s19a-retagged-deployment), [S04](../../SOURCES.md#s04-may-recordings), [S07](../../SOURCES.md#s07-wham-clips) or [S62R](../../SOURCES.md#s62r-remote-codas) |
| `file` | S19A: tag. S07: clip number. Others: name of the recording |
| `row` | S19A only: line in the CSV, the header is line 1. The same `row` as in retag_context.csv |
| `order` | S04 and S62R, calls marked by the source: place of the call in its worksheet when all rows are sorted by first click, from 1. Equal starts keep the order of the sheet |
| `found_s` | Only calls found by our program: where it found the first click, seconds from the start of the recording. Our own measurement |
| `clicks` | Number of clicks |
| `label`, `how` | See above |
| `chance` | Our score for "going down". Empty for `tag` |
| `fast_start` | 1 if the first five clicks take less than 0.5 s |
| `marked_by` | `source`: marked by the original team. `detector`: found by our program, nobody has confirmed it |
| `s07_clip` | S19A only: the S07 clip with the sound of this call, matched by click gaps within 0.5 ms. 89 calls |

`order` counts every row of the worksheet. Two recordings, CETI23-037 and CETI23-224, list many calls twice. We left out repeats of five clicks or more; six repeated calls of four clicks remain, none labelled. Tag calls credited to two wearers are left out, and so are the S04 views `sw140b_Coda_19`, `_21` and `_26`. One call can still be heard on two tags of 2018.

## Check

```sh
python3 -I experiments/dive-call-labels/check.py                      # should print check.txt
python3 -I experiments/dive-call-labels/check.py --s19a table.csv     # and 0 rows that differ from the S19A table
python3 -I experiments/dive-call-labels/check.py --s04 folder         # and 0 echo rows that differ from the wearer's calls
```

The first command recomputes all 1,156 tag labels from this repository. The last needs the S04 worksheets of [inputs.sha256](../inputs.sha256) and rebuilds caller, order and label of all 73 echo rows. The `chance` values cannot be recomputed here: [the programs](programs/) are given for reading and need the recordings, our folders and `fp.py` of pull request 2847. `judge.py` prints its own check with the older list of 76 echo calls; the numbers above use the corrected 73.

No sound, source click times, depths or source rows are included, only pointers, labels and our scores. The recordings were made by the Dominica Sperm Whale Project and Project CETI. Terms of S04, S19A and S62R are unclear, so fetch them from the original teams.

## What changed after review

@DenisSergeevitch checked the first version, [#3036](https://github.com/DenisSergeevitch/whales2human/pull/3036), and found these faults. The 462 measured calls did not change.

- **Wrong caller in four echo rows.** We had taken the loudest caller for the wearer. Now the worksheet decides: four rows of `sw140b_Coda_11` and `_13` lost their label and four others got one. All eight are "not diving".
- **Two meanings of "not diving".** Now one, see above. Three labels were removed.
- **Start times** of the source are replaced by `order`.
- **Credit** for S2B was missing.
- One Atlantic call, known by rhythm only, is no longer in this table.
- Found while fixing this: one S62R call, without a label, carried the click count of another call that starts at the same moment (4 instead of 6).
