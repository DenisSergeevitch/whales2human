# Could a rival on 705 be another group of the same series?

Exploratory audit by @alitsvin with Codex. [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536)
already found assignments after removing an expected partner. The BLE
[delay-vector](https://github.com/DenisSergeevitch/whales2human/pull/3414)
and [ship parallax](https://github.com/DenisSergeevitch/whales2human/pull/3426)
studies address instrument geometry. Neither checks whether the rivals
in this early-group roster have distinct timing support.

* Use the landbeam roster of reciprocal degree-one timing links. Keep
  corrected UTC starts before 5 November 2019. For each recording pair
  take the first (minute start, 384 index) with at least two 705 groups.
  Retain every other 705 group as a rival, before any directional ranking.
* Reconstruct the two sets of groups from the [#3139 helper](id_bandnull_approach.py)
  with its original recording correction (subtract 51 s on 384),
  complete paired minutes and first 30 s only. Use its unchanged early,
  groups and link functions. Verify indices, vectors and reciprocal links.
  For each rival apply link to the main 705 times then the rival times.
  The original screen takes pair differences under 2 s absolute,
  requires at least six matches in a 30 ms lag band, twice the strongest
  competing count over 100 ms away, and six ordered distinct matches.
  Report reverse-order disagreements as a tie diagnostic.
* Separately check whether that rival links to a different 384 group
  in this minute and each has degree one in the complete 384 × 705
  graph. Cross-tabulate both flags and count queries with any such
  rival, by day and pooled. Show single-date omissions. Any within-705
  match leaves an alternative explanation open. No match cannot rule
  out a shared emitter. Mutual links reuse the selection procedure,
  not independent source evidence. No later windows, waveform, identity
  or behavioral inference. Publish aggregates only.
