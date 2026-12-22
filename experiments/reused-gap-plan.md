# Can reusing a test gap in training improve a prediction?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before fitting

[#561](https://github.com/DenisSergeevitch/whales2human/pull/561)
showed that a test answer can reappear as an input. Its audit examined
the table and identified individual examples. It fitted no model.
[#314](https://github.com/DenisSergeevitch/whales2human/pull/314)
tested adding caller history across dates. Here isolate a different
question. Does **keeping the examples that contain the answer**, versus
dropping matched examples, reduce error for a local predictor? Near
neighbors may merely share a local rhythm. Use [S19A](../SOURCES.md#s19a-retagged-deployment)
only. Prior work and all recording dates are known. No claim about the
paper's algorithm, performance or independent replication.

## Freeze before scoring

1. At the marked start of B, predict its first gap in ms. Use adjacent
   switches A to B in either direction, same tag, at most 7 s apart,
   three or more clicks per mark. Require the immediately prior mark
   of A's class before A, and of B's class before B, each at most
   7 s back from that class's start. All three input gaps must be
   positive and complete at least 100 ms before B. Abstain otherwise
   or on invalid target. Use the alphabetically first tag with eligible
   pairs per date to avoid double views. Classes are local annotations,
   possibly pooled. A timing margin cannot establish hearing.
2. Use the mean target of the five nearest training examples, Euclidean
   distance on previous A, current A and previous B gaps divided by
   100 ms, A to B and previous B to B onset delays divided by 7 s, and
   B's binary class. Break ties by CSV order. No fitted scaling or
   tuning. Under five neighbors means abstain.
3. Deliberate stress test only. Hold out one vector at a time. For each
   test target find all training inputs using its exact row in **any**
   gap slot. Match each affected vector in CSV order without replacement
   to an unaffected training vector of the same tag and direction with
   nearest B onset within 60 s, tie to earlier CSV row. Require exposure
   and complete matching. Compare removing affected vectors (purge)
   against removing just their controls (placebo). Also keep all rows,
   then replace only occurrences of the answer as a training gap with
   the test case's previous B gap, recomputing neighbors. No change to
   training labels. Log whether any affected vector makes the top five.
4. Primary gain = purge MAE minus placebo MAE, paired on the same test
   rows, equal weight per date. Require at least five dates with matches,
   at least 1 ms gain, positive gain omitting each date in turn and
   lower error keeping the answers than replacing them. Fewer dates
   means inconclusive. Otherwise a failed condition retires this rule.
   Show date scores, all mistakes, sign-flip reference over date gains
   and examples in both directions if available. The 1 ms floor is a
   practical test threshold, not a sensory claim.
5. For a valid forecast comparison hold out each whole date, scoring
   **all eligible starts**, then the matched subset separately as a
   diagnostic. Compare the full predictor with the same predictor
   without either A gap and simply repeating B's last gap. Contrast
   unpurged row splits on the same cases. All views from a date stay
   together in the date test. Verify independently. Reuse and matching
   depend on future marks and cannot select live forecasts.
