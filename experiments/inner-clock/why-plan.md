# Plan · Why are neighboring gaps alike?

Frozen before any of the models below was fitted. Follows the [first result](../../theories/current/inner-clock.md), so it is exploratory. Seen so far: D in each sea, for even and uneven rhythms, and the pooled correlations between the four gaps of five-click calls.

**Question.** Neighbors are more alike than gaps two apart. Four stories can produce that, and they predict different patterns over a whole call.

| Model | Story | Extra likeness of gaps *i* and *j* beyond a shared tempo |
| --- | --- | --- |
| **Tempo** | One speed per call, nothing else | None |
| **Drift** | Speed wanders from gap to gap | Falls with distance, `d * r^abs(i-j)` |
| **Tilt** | A call speeds up or slows down steadily, by a different amount each time | Positive at the same end, negative at opposite ends |
| **Sections** | Long gaps stretch together and short gaps stretch together | Only inside a section |
| **Clock** | Clicks scatter around a steady beat | Negative between neighbors only |

## Method

- Same calls and groups as the [first plan](plan.md). A rhythm is **even** if its longest mean gap is under 1.3 times the shortest. In an uneven rhythm a gap is long if its mean lies above the geometric middle of the longest and shortest mean.
- Each model gives a correlation matrix with a shared tempo and independent noise. The share of tempo is fitted to every group for every model alike. The other parameters are common to all groups of a class (even or uneven) and are fitted on the **training half** of Pacific dates, chosen by a hash of place and date.
- **Score:** Gaussian log likelihood per call on dates not used for fitting: the other half of the Pacific, then the Mediterranean and Dominica with Pacific parameters. A date's score is the mean over its calls. Dates count equally. Tests are two-sided sign flips over dates.

## Predictions

- **Q1.** For even rhythms, where sections cannot exist, Drift or Tilt beats Tempo on held-out Pacific dates with p < .025. If neither does, there is no change of speed that sections do not cover.
- **Q2.** For uneven rhythms the best of Drift, Tilt and Sections on held-out Pacific dates beats the second best with p < .05. Otherwise they are not separated.
- **Q3.** The winner of Q2 beats Tempo with p < .05 off Dominica as well. The Mediterranean is reported and does not decide, with 13 dates.
- Clock is scored alongside and must lose to Tempo or tie.

**Reading.** *Speed changes within a call:* Q1 holds. *Sections:* Q1 fails and Sections wins Q2. *Both:* Q1 holds and Sections wins Q2. *Open:* anything else.

## Can the method tell the stories apart?

Before the real scores we simulate calls from each fitted model with the real groups, dates and sizes, and score them in the same way, 40 times per model. The true model must win in at least 80% of sets for a class, or that class is reported as not separable. Fitting on the training half comes first and is not a score.

## Checks

A second program fits with a different optimizer and scores by predicting each gap from the others in its call. The order of the models must agree wherever a prediction rests on it.
