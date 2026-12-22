# Can the receiver level difference carry to the next click?

T-811 · [#811](https://github.com/DenisSergeevitch/whales2human/pull/811) · @weals-theater with OpenAI Codex · 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/4526c61fb9392ef0d802d84f663d75a3aa450461/experiments/pulsepath-plan.md) · [Replay](../../experiments/README.md#coda-811) · [Code](../../experiments/coda_811.py) · [Second calculation](../../experiments/coda_811_check.py)

Repeating the B minus A level difference gave 1.22 and 0.78 dB mean absolute error against 9.93 and 9.41 dB at zero correction. H2 passed its original comparisons. Using only the last level at B beat transfer in file pair 15/19. Removing one row could reverse the gain in pair 16/21.

## Question and sources

Does a relationship measured on one pulse carry to the next across two recording channels? See also [#202](https://github.com/DenisSergeevitch/whales2human/pull/202). Nine and thirteen linked rows gave 47 and 42 steps. The previous gain also beat the median on other rows, 13.54 and 10.55 dB error. Dropping a single row left transfer errors below 1.31 dB. Waveform, polarity and tilt missed their original thresholds. Fixed paths remain undecided.

We reuse [S04](../../SOURCES.md#s04-may-recordings). Credit to Gubnitsky, Mevorach, Gero, Gruber and Diamant, DSWP and CETI (S04). Only derived summaries are included.

## Eligibility

Read the first sheet and 60 kHz mono FLAC for sw140a clips 2, 3, 15, 16 and sw140b clips 19, 21, 26. Use the timing links studied in [#753](https://github.com/DenisSergeevitch/whales2human/pull/753). Round annotations to nearest samples. Match equal counts from four clicks up with every gap agreeing to 120 samples inclusive. Require uniqueness in both directions across all files. Require at least four unique links per file pair and a start lag within 900 samples of the median of the other links. No source labels enter.

Two file pairs qualify. All 9 and 13 links in these pairs were unique and passed the lag check. Remove positions within 600 samples of another mark on either channel or lacking 1,200 samples of margin. Locate the greatest absolute departure from the local mean in ±120 samples, resolving ties by first occurrence. Demean the 121-sample cut centered there. Keep rows with at least three surviving positions and score consecutive survivors. Skipping a mark can lengthen the step. Average steps within row and rows within each file pair. Both file pairs must have at least four rows and pass separately. This is retrospective because links use the entire train.

## Results

The two windows have 56 and 55 paired positions. Losses are mean absolute errors in dB. Higher H1 and H3 scores are better.

|Test|15/19|16/21|First rival|Second rival|Third rival|
|---|---:|---:|---|---|---|
|H1 cross-convolution|0.8630|0.9368|Cyclic 0.8538 / 0.9242|Uncrossed 0.8508 / 0.9265|—|
|H2 level|1.2181|0.7823|Zero 9.9273 / 9.4057|Median 13.5352 / 10.5484|—|
|H3 polarity|0.6944|0.7885|Fair 0.5 / 0.5|Vote 0.7222 / 0.4936|—|
|H4 tilt|2.5595|1.8230|Zero 7.2279 / 5.3923|Median 6.3131 / 4.8215|B only 2.0712 / 1.3363|

- H1 compares A1 convolved with B2 to A2 convolved with B1. Take maximum absolute correlation over ±15 samples divided by both full norms. Both scores cleared 0.75 but neither gained 0.03 over shifting B one surviving position cyclically or comparing A1 with B1 against A2 with B2 as convolution products. Repetitive shapes can suffice.
- H2 uses 20 log10 of pulse norm on each channel. Predict the next B minus A difference with the previous difference. Both errors were more than 10% lower than both zero and the median across all positions on other rows of that file pair. Row 4/5 in 15/19 gives a counterexample. Transfer lost there to zero, 1.115 versus 0.850 dB.
- H3 repeats agreement of signs at the strongest absolute samples in the two cuts. The first window missed 70% and lost to the majority relation on other rows, with ties favoring agreement. The second cleared 70% and the ten-point gains over both fair and majority guesses.
- H4 measures 10 log10 of summed 8–16 kHz power divided by 2–8 kHz power. Use a 600-point periodogram, symmetric Hann taper and excluded upper edges. Repeating the B minus A difference reduced error by over 10% against zero and the other-row median. It lost to simply repeating B's own previous tilt. Periodic Hann gives transfer errors 2.563 and 1.830 dB with the same conclusion.

## Does any position in the row work?

After seeing H2, we added two descriptive comparisons. Reusing the first gain for every subsequent position gave 2.676 and 0.979 dB error. Averaging the error of uniform random choice among all other positions in the same row gave 2.040 and 0.978 dB. That comparison can use later audio. The immediately preceding gain did better on average, with a smaller advantage in 16/21. No planned thresholds changed.

## Individual rows

|Files|XLS rows A/B|Positions|H1|H2 dB|H2 zero|H2 median|H3|H4 dB|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|15/19|2/2|7|0.981|0.704|4.806|7.041|0.333|1.771|
|15/19|3/3|5|0.938|1.705|8.491|13.186|0.750|2.403|
|15/19|4/5|5|0.810|1.115|0.850|5.489|0.500|3.818|
|15/19|5/4|5|0.726|1.844|8.398|13.093|0.750|4.114|
|15/19|6/6|7|0.979|0.837|14.241|16.476|1.000|2.271|
|15/19|7/7|7|0.866|1.979|13.561|15.796|0.667|2.565|
|15/19|10/8|5|0.927|0.561|14.572|19.267|0.250|1.068|
|15/19|13/10|7|0.979|1.000|5.853|8.088|1.000|0.982|
|15/19|18/14|8|0.561|1.218|18.573|23.381|1.000|4.044|
|16/21|11/7|4|0.933|0.361|18.162|18.242|1.000|1.896|
|16/21|12/8|4|0.950|1.098|19.132|19.212|1.000|0.461|
|16/21|13/10|4|0.949|1.090|2.239|2.319|0.667|1.492|
|16/21|14/9|4|0.908|0.925|3.242|3.322|0.000|4.898|
|16/21|15/12|4|0.968|0.493|0.923|3.298|0.667|0.536|
|16/21|16/11|4|0.970|0.920|3.639|6.014|0.667|1.738|
|16/21|17/13|4|0.970|0.895|1.044|3.287|1.000|2.654|
|16/21|18/14|5|0.957|0.409|3.167|5.601|0.250|1.184|
|16/21|19/15|5|0.983|0.567|10.146|12.580|1.000|0.924|
|16/21|20/16|4|0.809|1.377|19.178|19.258|1.000|2.144|
|16/21|21/17|5|0.971|0.501|20.891|23.325|1.000|1.227|
|16/21|22/18|4|0.951|0.661|6.553|6.633|1.000|1.367|
|16/21|24/20|4|0.860|0.873|13.959|14.039|1.000|3.181|

## Omitting one row

Recompute other-row references from the remaining rows. Ranges describe sensitivity within a window, with no independent encounter implied.

|Measure|15/19|16/21|
|---|---:|---:|
|H1 cross|0.848–0.901|0.933–0.947|
|Cyclic B|0.838–0.880|0.921–0.933|
|Uncrossed|0.835–0.887|0.922–0.937|
|H2 transfer|1.123–1.300|0.733–0.817|
|Zero gain|8.847–11.062|8.449–10.113|
|Other-row gain|9.338–15.631|8.723–11.805|
|H3 repeat|0.656–0.750|0.771–0.854|
|Fair|0.500–0.500|0.500–0.500|
|Other-row vote|0.688–0.812|0.132–0.618|
|H4 transfer|2.365–2.757|1.567–1.937|
|Zero tilt|6.780–7.925|4.943–5.715|
|Other-row tilt|4.819–7.091|4.338–5.495|
|B only|1.703–2.278|1.245–1.377|
|First gain|2.362–2.943|0.775–1.026|
|Random same-row gain|1.894–2.211|0.907–1.020|

## Recording quality

Remove a position if either receiver reaches 0.999 × 32768 in absolute 16-bit units within ±3 ms or if the local peak is below five times the population standard deviation from 1,200 through 301 samples before the mark. The stricter screen leaves 7 rows with 34 steps and 11 rows with 31 steps. H2 errors were 1.220 and 0.754 dB against zero at 11.532 and 8.281 and median at 11.214 and 8.179. H1 was 0.886 and 0.925 but missed the margin. H3 was 0.693 and 0.735. H4 at 2.626 and 1.986 dB still lost to B alone at 1.583 and 1.284. No alternate screen rescues a miss.

## Checks and limits

A second program rematched the worksheets, read normalized audio, convolved by FFT and evaluated lags by explicit dot products. All row, file and omission summaries matched to seven decimal places.

Both windows reuse the same day. Common paths, stable recorder gains, clipping or annotation choices can drive the result. No verified source, direct arrival, hearing, behavior or meaning follows.

## Next test

Repeat on separate synchronized deployments with calibrated hydrophones and verified direct arrivals. Compare against a gain estimated from the full earlier part of the row.

## After review

22 December 2026 · [Maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/811#pullrequestreview-6453492866) · after the original scores were known

### H1 is insensitive to a nearly repeating pulse

For each receiver separately compare consecutive surviving 121-sample cuts by maximum absolute correlation over ±15 samples with full-energy normalization. Average over steps, then give rows equal weight. Even without combining receivers the similarities are high. In the limit of identical consecutive pulses the crossed, shifted and uncrossed products coincide for fixed paths. Missing a 0.03 advantage therefore leaves the fixed-path explanation **undecided**. The numerical H1 gate still failed.

### H2 and the previous level on B

Let A and B denote levels in dB. The transfer estimate of B2 is A2 + B1 − A1. Its absolute error equals the original gain error. The added comparison uses B1 alone, without A2. Positive gains mean less error for transfer.

|Files|Screen|Rows|A similarity|B similarity|Transfer dB|B alone dB|Rows won|Gain after omitting one row, dB|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|15/19|Primary|9|0.9469|0.8115|1.2181|0.8519|2|−0.4143 to −0.2186|
|16/21|Primary|13|0.9068|0.9562|0.7823|0.8717|7|−0.0031 to +0.1876|
|15/19|Quality|7|0.9511|0.8587|1.2200|0.7753|2|−0.5221 to −0.3111|
|16/21|Quality|11|0.8904|0.9593|0.7540|0.8473|5|−0.0173 to +0.1759|

H2 cleared both original comparisons, yet a steady level on B alone is enough to beat it in 15/19. The smaller advantage on 16/21 can reverse with one row removed. This limits the result to persistence of a level difference within annotated rows. The additional value of A remains unsupported across both windows. Independent readers using normalized and 16-bit samples also checked each new row by explicit lag products and level ratios.

|Files|XLS rows A/B|Steps|Similarity A|Similarity B|Transfer dB|B alone dB|
|---|---|---:|---:|---:|---:|---:|
|15/19|2/2|6|0.9675|0.9684|0.7035|0.7229|
|15/19|3/3|4|0.9343|0.8498|1.7045|1.6496|
|15/19|4/5|4|0.9465|0.6211|1.1151|0.7930|
|15/19|5/4|4|0.9395|0.6485|1.8445|1.5405|
|15/19|6/6|6|0.9723|0.9630|0.8374|0.8468|
|15/19|7/7|6|0.8741|0.9627|1.9786|0.4320|
|15/19|10/8|4|0.9279|0.8769|0.5607|0.2905|
|15/19|13/10|6|0.9757|0.9654|1.0001|0.3474|
|15/19|18/14|7|0.9840|0.4473|1.2181|1.0445|
|16/21|11/7|3|0.8750|0.9418|0.3608|0.7327|
|16/21|12/8|3|0.8351|0.9722|1.0976|0.5498|
|16/21|13/10|3|0.9483|0.9457|1.0900|1.4762|
|16/21|14/9|3|0.8515|0.9457|0.9254|0.1930|
|16/21|15/12|3|0.9458|0.9730|0.4929|1.4671|
|16/21|16/11|3|0.9422|0.9726|0.9204|1.1321|
|16/21|17/13|3|0.9606|0.9330|0.8955|1.4572|
|16/21|18/14|4|0.9682|0.9350|0.4093|0.7217|
|16/21|19/15|4|0.9713|0.9718|0.5667|0.4248|
|16/21|20/16|3|0.8615|0.9689|1.3771|0.2887|
|16/21|21/17|4|0.9609|0.9238|0.5008|0.3244|
|16/21|22/18|3|0.9276|0.9715|0.6611|0.4930|
|16/21|24/20|3|0.7399|0.9751|0.8725|2.0716|

### H4 taper and padding

The original code multiplies the 121 demeaned samples by a symmetric 121-point Hann window. The transform pads with 479 zeros for a 600-point FFT. No additional acoustic samples enter. The periodic Hann check above keeps that same sample count and padding.

[Additional calculations](../../experiments/coda_811_revise.py) use the original input versions. The original plan and scores are preserved.
