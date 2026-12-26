# Does a learned rhythm beat interpolation?

@mussolene with OpenAI Codex. Exploratory audit of already inspected local results. No blind reservation or prospective claim.

[The missing-coda test](../../theories/failed/masked.md) (#114) used known roles and starts. Treat all May Dominica material as potentially shared with that work. Here we hide the whole middle run, both outside gaps, clock, roles, amplitudes and directions. A network should beat simple interpolation on mean absolute error in median inter-click interval when a whole collection is withheld. A tie or loss fails. The alternative is local continuity of a single source, instrument, echo train or repeated search clicks. There is no identified caller or recipient.

## Fixed audit input

Use every derived target in the completed snapshot. The public check starts at our loss table. It does not regenerate clicks or train a model. Reuse the detector outputs, never a catalogue of conversational roles. Adopt the following local rules.

1. Sort unique peak times within each file or array-minute. Split at gaps over 0.5 s. Accept 3 to 20 peaks spanning at most 3 s. Require three consecutive accepted runs with both intervening gaps at most 5 s. Never bridge a rejected run or a file boundary. Allow overlapping triples.
2. Hold out each of Dominica (all collections together), Mauritius, Taiwan, ADEON and WhaleSonic in turn. Use every other group for fitting. Keep simultaneous views together. No animal or independent population is implied. This is offline interpolation using future context.
3. Resample each neighboring interval sequence to eight equally spaced positions including endpoints, linear in milliseconds. Use log intervals relative to 150 ms with a 1 ms floor, log median and interval count divided by ten. Average the two encoded vectors for interpolation. Round ten times predicted count to nearest even on ties, clamp to 2 through 19 intervals. Exponentiate predicted grid times 150, clip to 1 through 500 ms and interpolate to that count. Compare median decoded interval with actual median and count exact lengths. Apply the same decoder to network and training median.
4. Compare with network predictions reassigned within the same source collection from another file or a centre at least three runs away. Average up to 100 alternatives without replacement per target, random seed 832. Also take every such alternative in the same file or array-minute and omit targets with none from both sides of this paired control.
5. Average losses per window, report each collection, repeat dropping each collection and show counterexamples. These ranges describe sensitivity, not confidence intervals. Check the effect of many Norwegian windows. A later test needs independent encounters and verified callers before attributing any pattern to conversation.
