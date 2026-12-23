# T01 · Audit the paired-follow claim

## Question and status

Does a fast five-click opening predict a second whale's next departure? This is an **exploratory audit** of the proposed W05 claim in open PR [#937](https://github.com/DenisSergeevitch/whales2human/pull/937). Its displayed outcomes were already inspected in the main repository before this plan was written. It cannot provide confirmation.

## Frozen audit

- **Acoustic distinction:** a fast versus slow five-click opening, as coded in `experiments/dive-events.csv`.
- **Prediction time:** by the fifth click. The proposed outcome window is the event row's recorded departure classification; the file contains no separately keyed listener outcome.
- **Caller and recipient:** proposed caller is the source of the opening; a second whale would need an independently linked movement record. No such link is encoded in the event table.
- **Behavior and horizon:** descent / moving away in the recorded event. The source summary has no explicit elapsed horizon.
- **Unit:** event row, grouped by date for descriptive breakdown. Paired starts are separately counted by row and recording.
- **Primary score/comparison:** counts and rates for fast (20 rows) versus slow (25 rows), then check whether these observations identify a recipient. A result on the caller's row does not qualify as a listener forecast.
- **Strongest rival:** the sound and departure are both consequences or measurements of the same whale's movement or a shared departure cycle.
- **Timing challenge:** in `experiments/paired-starts.csv`, compare each later start with the arrival of the earlier call's second click (`margin_ms`). Negative margin means the later start preceded that click at the recorder. Under the direct-path and correct-assignment assumptions, that click cannot be a cause of the earlier start.
- **Failure condition:** any claim that these tables demonstrate a listener forecast fails if the movement cannot be tied to a separate recipient, or if it was already underway before the cited cue. A nonnegative result is inconclusive, not evidence of no effects in other encounters.
- **Splits and independence:** all summaries are previously used, mostly Dominica dates. Keep each recording/date together. No held-out or independent biological test is available in these files.
- **Input versions:** three committed CSV summaries on the current main checkout; no external inputs. Exact hashes and row counts will be emitted by the scorer.
- **Manual assumptions:** `both_split` and `margin_ms` are accepted as recorded annotations, not independently re-derived from waveform data. Sound paths and individual identities remain unresolved.

## Data already examined

`experiments/dive-events.csv`, `experiments/paired-starts.csv`, `experiments/two-tag-starts.csv`, `discoveries/paired-starts.md`, and the open-PR description and diff for #937. The result will be labelled exploratory and will not tune cutoffs against these outcomes.

## Decision

If the recorded outcome is not demonstrably the second whale's movement, conclude that the tested tables do not establish a listener forecast. Report the exact counts, preserve exceptions, and state what a decisive next dataset must link and time.
