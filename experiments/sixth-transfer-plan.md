# Will the minority timing cue survive transfer to Dominica?

21 December 2026 · T-886 · @weals-theater with OpenAI Codex · exploratory

The [earlier fit](../theories/current/sixth-code.md) cut Brier by
0.35% on 91 Galápagos rows, lost to prefix rates on later dates and
failed the date omission check. The longest-gap rule stays retired.
We know other Dominica analyses (#58, #345, #597, #679, #769) and
the length distribution of [S58B](../SOURCES.md#s58b-spectral-labels).
There are 153 automatic strings at least six letters long. We have
not checked minority outcomes, support after joining or these scores.

Train on all 91 [S03](../SOURCES.md#s03-galapagos-codas) cases.
Do not recalibrate on Dominica. From S58B codasp.csv and codamd.csv
join unique codanum to unique codaNUM2018 in [S19A](../SOURCES.md#s19a-retagged-deployment).
Require focal True on both S58B files, Focal 1 and Whale 1 in S19A,
positive ID excluding 9999, valid REC with underscore, identical
wearer names ignoring case and surrounding whitespace, matching
click count, positive gaps and duration agreement within 1 ms of
their sum. Exclude equal-length focal marks on a different tag
that date matching every gap within 2 ms. Use each coda only once.
Require complete a/i strings, six or more marks and the first-five
minority at least once in positions 2–5. Keep dates with ≥2 cases.

After the fifth label predict the minority at six. The added feature
is mean log gap before the minority. Freeze the original stronger
ridge, smoothed exact-prefix rate and all four gap rotations from
the [first plan](sixth-code-plan.md). The history includes all switch
indicators. As a sharper placebo replace the added cue alone by
each S03 cue sharing the exact first five labels. Average losses
over those donors. Report abstentions for unseen prefixes.

Give dates equal weight after averaging Brier within date. With ≥20
rows on ≥5 dates and ≥4 per class retire transfer if the added fit
fails to beat history, prefix rate or rotations. Also retire if it
loses or ties against exact-prefix donors on a subset meeting those
same floors. Advance only with ≥1% gains over all four on supported
sets, each date omission positive for all comparisons and positive
gains after dropping the most represented wearer (alphabetical tie).
Otherwise open. Check by independent arithmetic. This is transfer
across recording sets, not proof of online codes. Full-coda processing
or caller mix might explain a gain. No identified recipient or action.
