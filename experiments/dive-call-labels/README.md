# T-3036 · Diving calls of sperm whales off Dominica, one table

**696 calls are labelled as made on the way down, and each label says how it is known.** For 462 a tag on the caller measured it. The same table holds 741 calls known not to be made going down, so the two can be compared, and 1,478 calls whose direction is unknown.

2026-12-25 · data table, no new finding · @crimeacs · [#3036](https://github.com/DenisSergeevitch/whales2human/pull/3036) · [calls.csv](calls.csv) · [Check](check.py)

| `how` | Diving | Not diving | What it rests on |
| --- | ---: | ---: | --- |
| `tag` | 462 | 694 | The wearer sank faster than 0.2 m/s at the call ([retag_context.csv](../galapagos-ocean/extensions/dominica/retag_context.csv)) |
| `echo depth` | 29 | 47 | Depth from surface echoes on three tags of May 2018, read by @ponikarovskii in [T-2054](../../theories/current/fast-call-deeper.md). That page is marked inconclusive |
| `rule` | 204 | none | Our guess from the call itself, see below. No depth is known |
| `rhythm only` | 1 | none | Five even quick clicks in one Atlantic recording. Direction never checked there |

An empty label means **not known**. It does not mean "not diving".

## Which rows to use

- **For a claim, use `tag`.** Add `echo depth` only as a separate group.
- **Never use `rule` rows to study rhythm, tempo or type.** Rhythm is what labelled them.
- The `rule` rows find candidates to listen to. The clips of S04, S07 and S62R do not say who called.
- These are the recordings behind [W02](../../discoveries/dive.md) and [T-1947](../../theories/current/way-down.md), so they are not new evidence for either.
- "Not diving" for `tag` means level, rising or sinking more slowly than 0.2 m/s.

## The rule

A call gets the label when both hold: its first five clicks take less than 0.5 s, and at least 90% by our score of the 15 most similar tag calls, in rhythm and sound, were made going down (`chance`). The fast start is W02 of this project.

- Tag calls with a fast start: 270 of 289 went down. 15 of the 19 others are FORK's.
- It misses much: 192 of 462 diving tag calls have no fast start.
- On 165 calls with a known direction that were scored from sound, the rule named 49 and all 49 went down. 61 calls went down. They come from one whale of S07 and three tags of 2018, a few occasions only.
- With click times from our call detector instead of the published marks, 51 of 51 calls with a chance of 90% or more went down. The detector was trained on part of these recordings.

A search for such calls in other seas with the same pattern failed. Our open pull request 2847 reports it.

## Columns

| Column | Meaning |
| --- | --- |
| `source` | Entry in [SOURCES.md](../../SOURCES.md): [S19A](../../SOURCES.md#s19a-retagged-deployment), [S04](../../SOURCES.md#s04-may-recordings), [S07](../../SOURCES.md#s07-wham-clips), [S62R](../../SOURCES.md#s62r-remote-codas) or [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) |
| `file` | S19A: tag. S07: clip number. Others: name of the recording |
| `row` | S19A only: line in the CSV, the header is line 1. The same `row` as in retag_context.csv |
| `start_s` | First click, seconds from the start of the recording. Empty for S07, where a clip is one call |
| `clicks` | Number of clicks |
| `label`, `how` | See above |
| `chance` | Our score for "going down". Empty for `tag` |
| `fast_start` | 1 if the first five clicks take less than 0.5 s |
| `marked_by` | `source`: marked by the original team. `detector`: found by our program, nobody has confirmed it |
| `s07_clip` | S19A only: the S07 clip with the sound of this call, matched by click gaps within 0.5 ms. 89 calls |

Seven pairs share a recording, a start and a click count; all in S62R, none labelled. They look like one call marked twice in the source. Tag calls credited to two wearers are left out. One call can still be heard on two tags of 2018.

## Check

```sh
python3 -I experiments/dive-call-labels/check.py            # should print check.txt
python3 -I experiments/dive-call-labels/check.py retag.csv  # with the S19A table: also 0 rows that differ
```

The first command recomputes all 1,156 tag labels from this repository. The `chance` values cannot be recomputed here: [the programs](programs/) are given for reading and need the recordings, our folders and `fp.py` of pull request 2847.

No sound, click times, depths or source rows are included, only pointers, labels and our scores. The recordings were made by the Dominica Sperm Whale Project, Project CETI and the ADEON team. Terms of S04, S19A and S62R are unclear, so fetch them from the original teams.
