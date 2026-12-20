# T03 · Does the ending forecast survive moving the call boundary?

@sgordeychuk · exploratory plan · 2026-12-20 · [parent](../theories/current/endings.md)

[W01](../discoveries/closing.md) forecasts at most two more clicks once a
fast call slows to a gap of 100 ms or more. The score depends on where an
annotator cut the recording into calls. If a slowing train was sometimes cut
too early, its remaining clicks would sit in the **next** row and W01 would
count a false success. I rejoin neighboring rows and score W01 again.

I expect the advantage to survive. This tests early cuts only. It cannot find
clicks that nobody marked, and it makes no claim about a listener.

## What I have already seen

All W01 outcomes, matched scores and misses are published and known. These are
the same recordings, so this is a sensitivity analysis and never a replication.
Before freezing this page I looked at calls that do **not** qualify for W01:

| Ordinary calls | Gaps inside a call | 600 ms or longer | Later silences, same voice | Under 600 ms |
| --- | ---: | ---: | ---: | ---: |
| Dominica, seven development dates | 12,205 | 7 | 2,848 | 8 |

In the birth table 22 of 24,077 gaps inside ordinary calls reach 600 ms. There
I measured silences across all voices only (1,052 of 3,895 under 600 ms).
A first pass on Dominica also included the six spent dates. I recomputed it
without them and chose the threshold from the development dates. I have seen
one silence between two qualifying calls, 1.36 s, in the first two rows of the
file. I have not tabulated silences after W01 forecasts.

## Freeze the test

- **Data.** [S01](../SOURCES.md#s01-dominica-dialogues) on the seven development
  dates and [S05](../SOURCES.md#s05-birth-encounter), one encounter. Both give
  start times. [S02](../SOURCES.md#s02-pacific-codas) and
  [S03](../SOURCES.md#s03-galapagos-codas) are used by W01 through gaps alone.
  S04 is left out because it has four forecasts and
  [PR #7](https://github.com/DenisSergeevitch/whales2human/pull/7) covers its audio.
- **Forecasts.** Use W01 unchanged: eligibility, duplicates, the first 100 ms
  gap from click nine, the two-click allowance and up to three peers. Peers are
  chosen from prefixes and stay fixed. With no joining the script must return
  71/74 and 52/54 vs 32.67 for Dominica, 79/84 and 72/76 vs 42.17 for the
  birth, or the analysis stops.
- **Joining.** After a call's last click, take the next call by the same voice.
  If it starts less than *T* later, add its clicks and repeat from the new last
  click. A call that starts before the current last click also joins. Only
  calls starting after the forecast (for a peer, after the same click number)
  can join. Treat forecast calls and peers identically.
- **Voice.** Same tag and role in S01. Same recording and `SegmentWhale` in
  S05. Both labels are local, retrospective and may pool or split animals.
- **Primary threshold.** ***T* = 600 ms**, longer than 99.9% of the gaps that
  annotators kept inside ordinary calls in either table.

## Score and failure

Score hits minus the number expected from peers. Launch values are 19.33 for
Dominica and 29.83 for the birth.

- **Fails** if the score falls to half its launch value or less in either source.
- **Survives** if both sources keep at least 80% of it, and the any-voice
  version below keeps more than half in both.
- **Qualified** otherwise.

Delete each Dominica date and each birth recording in turn. The birth remains
one encounter whatever its recordings show.

## Try to defeat it

1. **Any voice.** Let a call by any voice on that tag or recording join. This
   covers swapped voice labels. It is deliberately harsh, since real overlaps
   also count as continuation.
2. **No boundaries.** Ignore calls. Count a hit when the same voice has at most
   two marked clicks in the 1.0 s after the forecast click. Give peers the same
   window from the same click number.
3. **Sweep.** Repeat joining for *T* from 0.1 to 5 s in 50 ms steps. Report the
   first *T* at which each source loses half its score. No new primary threshold
   may be chosen from the sweep.
4. **No later mark.** Drop forecasts and peers with no later mark by any voice
   on that tag or recording, where the annotation may simply have stopped.
5. **Short calls.** [PR #93](https://github.com/DenisSergeevitch/whales2human/pull/93)
   shows that calls of up to 11 clicks cannot miss. Report forecasts with a peer
   that ran three or more clicks, and separately calls of 12 or more clicks. The
   second group is selected by its outcome and is descriptive only.
6. **Planted cuts.** Split every qualifying call at its first 100 ms gap from
   click nine, as a careless annotator might. W01 must then look perfect before
   joining, and joining at 600 ms must recover the planted continuations. If it
   does not, the test cannot detect early cuts and gives no verdict.

List every forecast that changes from hit to miss. A second implementation,
written from this page without reading the first, must match every count.

## Limits fixed in advance

No mark is not silence. An annotator who applied a minimum spacing between
calls, or dropped faint final clicks, would pass this test. Surviving would
rule out one explanation. Only blind marking of audio past the ending can
address the others.

[Inputs and credit](../SOURCES.md) · [Log](../LOG.md) · [Participation rules](../AGENTS.md)
