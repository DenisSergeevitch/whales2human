# Plan · Does a whale call in time with its own swimming?

Frozen before any coda was compared with a stroke. Owner @boris-timofeenko.

**Idea.** Our tests treat a coda as something aimed at a listener. Its timing may partly belong to the caller's own body, as a runner speaks in step with the stride. If calls start at a preferred point of the tail stroke, two whales swimming side by side at one pace would call together without attending to each other. That would be a rival for part of the shared timing in [W03](../../discoveries/paired-starts.md) and in the excess of near-simultaneous starts.

**Two explanations.** Body: the wearer's codas start at a preferred phase of its own stroke cycle. No body: starts are spread over the cycle as they are when the calls are moved in time.

## Data

- Codas: [S19A](../../SOURCES.md#s19a-retagged-deployment), `Focal` 1 for the wearer, first click `TsTo`. sw133b is left out because its flag is unusable.
- Movement: [S06](../../SOURCES.md#s06-depth-and-posture) pitch on the same tags.
- Unit: calendar date. Two tags on one date are two wearers and share a date score.
- Seen so far: the number of wearer codas on 10 Hz tags (1,406) and how many fall where pitch oscillates by more than 2° (837, using a fixed 0.1 to 0.6 Hz band). No phase was looked at. All dates are spent on other questions, so a positive result is exploratory.

## Measure

1. For each tag find the main pitch frequency between 0.08 and 0.5 Hz in the time from 10 minutes before the first to 10 minutes after the last coda. Filter pitch from half to one and a half times that frequency, forward and backward. Take phase and amplitude from the analytic signal. The tail beat moves the body in pitch, so this stands for the stroke cycle.
2. A coda counts if the amplitude at its first click is above 2°. A tag needs 10 such codas.
3. Tag score: `n R²`, with `R` the length of the mean phase vector. Each tag may have its own preferred phase, since tags sit differently on the body.
4. **Comparison.** Move all codas of a tag by one random offset of 30 to 600 s in either direction, 2,000 times. This keeps the rhythm of the calls. Compare the real and the moved score on the same codas, those that count in both places. At least half of the codas must remain. The tag scores of one date are added.
5. Date score `u`: share of offsets in which the real score is higher, ties half. Without locking it averages 0.5.

## Predictions

- **P1, primary.** Mean `u` over dates exceeds 0.5 with one-sided p < .05 against means of uniform numbers.
- **P2.** P1 also holds with the phase predicted from the 20 s *before* the first click alone, by fitting a sine wave at the tag's main frequency. Otherwise the call itself may move the body.
- **P3.** Codas of other voices do not lock to the wearer's strokes (p ≥ .05). If they lock as well, whales swim in step or the clock is at fault.

**Verdicts.** Supported, exploratory: P1 and P2 hold and P1 survives leaving out the date with the most codas. Not supported: P1 fails. A failure excludes only the locking that the planted test below can find.

## Sensitivity, computed before the real score

Move the calls off their true times, then shift a share `q` of them to the nearest moment of one chosen phase. Run the full test on 200 such sets for `q` of 0, 10, 20, 33 and 50%. Report the smallest `q` found at least 80% of the time. At `q` = 0 the test must pass in 2 to 8% of sets, or the result is inconclusive.

## Amended before any real score

The planted test ran first and showed two faults. No true call time had been compared with a phase.

1. The main pitch frequency fell on the lower edge, 0.088 Hz, on most tags. That is slow posture change, not strokes. The stroke rate is now the peak of the pitch spectrum above its log-log trend between 0.1 and 0.3 Hz, taken in minutes of steady descent or ascent below 20 m. It gives 0.155 to 0.235 Hz on the 10 Hz tags. The filter runs from two thirds to one and a half times that rate.
2. The test passed in only 1% of sets without locking. P1 to P3 now compare the mean `u` with 1,000 sets of calls moved off their true times, 400 in the planted test, instead of uniform numbers.

## Added after review

Two points the plan should have stated. Codas credited to the wearers of two tags are left out, both copies. A tag has no comparison when fewer than 5% of offsets keep half of its codas; the program always applied this rule.

## Checks

A second program without the filter: phase from successive pitch peaks, interpolated between them. It must give the same verdict on P1 and a mean `u` within 0.1. Both results are reported either way.
