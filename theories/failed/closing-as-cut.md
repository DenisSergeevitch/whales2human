# T-2902 · The gap that warns of an ending can already cross it on 40 of 95 decisions

**Allowing the cut just before the triggering gap recovers 79 of 115 marked ends, against 43 when a cut must follow it.**

[W01](../../discoveries/closing.md) asks how many clicks remain inside an
already selected call. On the intact Dominica rows I reproduce 71 of
74 within two, with 8 exact, 46 one and 17 two clicks away. Three last
longer and 41 give no warning. Ending the file at the trigger would
guarantee 74/74 by construction.

What happens when the decoder knows the first mark but sees every
subsequent mark on that tag without row labels? It waits three marks
past the warning and cuts before the widest of those three gaps.
The rival can pick the triggering gap as well. This is offline. A gap
between annotated calls can span missing recording time.

* Of 115 eligible openings on five of seven reused dates, 18 fail
  the opening screen in the merged stream and two have no trigger.
  Among the 95 decisions the proposed cut is early four times and
  late 48 times. Always picking the next click gives 27/115.
* In 44 decisions a different row supplies the trigger's right edge,
  40 already past the marked end. All 36 rival-only successes cut
  **before** this edge. CSV row 45 cuts one mark early under the
  proposal, row 56 three late. In the 43 spans with other marks
  the proposal gets 13 right, 12 wrong and abstains on 18.
* On 2 March 2015 the score is 27 vs 43 of 57. Removing each date
  in turn leaves a deficit of 20–36. Deleting the interior tenth
  mark where possible (83 rows) gives 46 vs 78 on the same 115.
  The predicted advantage fails both ways.

The label of each ending is an annotation. [T-2698](../../theories/current/ending-sound.md)
already flags possible missing marks. A supplied start, selection on
intact rows and absent unmarked clicks all favor this task. Nothing here
validates exact starts, audible silence, caller identity or an accuracy
rate on continuous audio.

## Scope and checks

A second implementation independently rebuilt the five date counts, masks, abstentions and paired differences. The extra split by source row describes the errors after scoring.

Test both sides of the gap on continuously covered audio with independently marked starts and ends.

[S01](../../SOURCES.md#s01-dominica-dialogues) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902). [Plan](../../experiments/closing-as-cut/plan.md) · [Replay and credits](../../experiments/closing-as-cut/README.md) · [All counts](../../experiments/closing-as-cut/result.txt).
