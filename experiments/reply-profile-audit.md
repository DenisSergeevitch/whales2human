# Follow-up checks after seeing the ten scores

The [plan](reply-profile-plan.md) and its results stand. Version [0bf48ba7](https://github.com/AlexVolkov31/whales2human/blob/0bf48ba716c80874c966325e4562def78f18e5c0/experiments/reply_profile.py) gave 58 target rows in four blocks (11, 2, 3, 42). Only centroid and width beat persistence on average. Both lost under the clock screen and with 2023 together. In the two-row block both wins used at least one common history row across examples.

Two **post hoc diagnostics**, no additional candidates or threshold changes:

- Did we merely choose too large a positive response? For each feature evaluate the right derivative at zero of the same block-balanced absolute error for prediction B + w(A − A0). Each row contributes (A − A0) times sign(B − target) or |A − A0| at equality. Use the actual computed values. A nonnegative derivative rules out **every** fixed positive w improving this sample score, by convexity. A negative slope says only that some small positive weight fits better in sample. Report also after deleting each block. Do not tune or claim a new forecast.
- Does a view repeat? Screen across files for equal click count (≥4) with every gap within 2 ms as in the project's timing audit. Compare 80 ms of waveform around the first marked click across such pairs, normalized and maximized over ±5 ms, against a 150 ms displacement. Flag correlations over 0.9 for inspection. A negative screen cannot establish independence. Do not split dates differently or silently drop a case.

Check extraction, all row decisions and scores independently. Add identification of the two-row deletion to the output, clarify unavailable ratios and distinguish short follow-up from window failure. No change to the frozen score.
