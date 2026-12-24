# A reduced list can still exclude the right label

@alitsvin with Codex · [T-1441](https://github.com/DenisSergeevitch/whales2human/pull/1441)
· [Exploratory plan](id-candidates-plan.md) 9580b271d · [Code](id_candidates.py)

**Retire the 0.10 ms screen for excluding names.** It retained all six
returning tag labels, but only 153/190 catalogue labels. In 15 of 85
single-name clip lists the only suggestion was wrong. Neither a short
list nor a high inclusion rate establishes identity. Keep an unrestricted
unknown option even with only one match.

## Review task

Take every candidate whose median delay differs from the query by at
most 0.10 ms. Withhold an empty list and refer the whole roster to a
reviewer. An empty list therefore saves zero comparisons and gets zero
inclusion credit. A nonempty list missing the true name is a direct
exclusion. Compare inclusion with a uniform list and a frequency-based
list of exactly the same size, splitting boundary ties. Savings count
names removed, not elapsed review time. Average by recorded name before
averaging names. All views from the test date are held out.

| Panel | Strict inclusion | Mean saving | Frequency | Uniform | Nonempty miss |
|---|---:|---:|---:|---:|---:|
| Returning tags |100%|79.46%|44.44%|20.54%|0%|
| Mono clips |82.51%|63.86%|31.77%|25.63%|6.99%|

The 90% inclusion requirement failed on clips under every leave-one-name
summary (80.01–86.78%). Tag results passed both limits and controls
after each name deletion, but have only three returning names.

## Recorded wearers

Apply [T-1057](../theories/failed/shortlist.md) selection to Assayag
et al. [S19A](../SOURCES.md#s19a-retagged-deployment) and Beguš et al.
[S58B](../SOURCES.md#s58b-spectral-labels), DSWP recordings. Of 1,423
focal rows, remove 109 cross-tag disputes, 69 disagreements, 53 failed
joins, one long and one invalid row. 1,190 series yield 6,221 valid
pulse intervals. Use the first 16 in each of 12 deployments with 128
available. Eligibility is retrospective. Aggregate medians by deployment
then name, requiring 16 per reference deployment. Rank alternatives by
number of eligible deployments. A wearer label is not a verified source.

| Tag | Roster | List | Recorded label included |
|---|---:|---:|---|
| sw078a |11|2|FORK|
| sw085a |13|2|FORK|
| sw090b |12|2|FORK|
| sw091a |12|4|TBB|
| sw114b |13|2|JOCASTA|
| sw133a |13|1|JOCASTA|

All six naturally missing labels yielded nonempty suggestions, including
one singleton. Removing the true label from the six known queries left
four false singletons, one empty set and one three-name set.

## Catalogue clips and an exploratory extension

Use [T-1399](https://github.com/alitsvin/whales2human/blob/4a8b4ddde1323ccc2c9c090cfe780b99827a2622/experiments/id-pulse.md)
unchanged. Of 362 attempts 257 matched, 231 had labels and 190 qualified
on six dates. At clip end compare strongest delay to each training
label's pooled median. Frequency counts training clips. The annotation
process used acoustic evidence. These panels may share animals.

| ID | Clips | Included | Nonempty misses | Included with split clicks |
|---|---:|---:|---:|---:|
|5560|66|46|10|56|
|5561|45|39|3|41|
|5703|49|41|3|46|
|5727|30|27|0|28|

The original rule gave 21 empty, 85 single and 84 double lists. After
observing those errors, we planned a [sensitivity](id-candidates-plan.md)
at eb754ae06. Add names matching the odd or even matched clicks, with
unchanged full references. This recovered 18 labels without losing any.
Of 190 lists, 10 were empty, 80 single, 95 double, four triple and one
had four suggestions. Eight singletons were wrong. Removing the true
label created 102 singletons versus 98 with the original rule.

Inclusion rose to 90.79% with equal label weights (171/190 pooled).
Savings were 66.29%. Taking the same number of nearest full peaks with
fractional ties gave 87.38%. Frequency and uniform controls scored
34.35% and 28.75%. Without 5703 or 5727 the union fell below 90%
(89.76% and 89.95%). Keep this exploratory. A separate agent reproduced
primary counts using independent set arithmetic. Seek independently
localized calls including animals absent from the roster.

## Replay

For the first panel follow T-1057's pinned input layout. Use Python
3.11 with S19A/retagged.csv and S58B/codamd.csv under the input root.

```sh
python3 -IB experiments/id_candidates.py ../inputs
```

For the second use T-1399's Python 3.8.1 setup and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues) plus Paradise et al.
[S07](../SOURCES.md#s07-wham-clips), DSWP CC BY 4.0 mono clips 1–362
at a2e5d6dd. Inspect the pinned scripts. Summary vectors are inclusion,
saving, frequency, uniform, nonempty miss and nearest-list credit.

```sh
git fetch https://github.com/alitsvin/whales2human.git c9ee6374f7b2403bd139ad3f46ed9d5989c07e68 4a8b4ddde1323ccc2c9c090cfe780b99827a2622
wave=$(mktemp experiments/wave.XXXXXX)
git show c9ee6374f7b2403bd139ad3f46ed9d5989c07e68:experiments/id_waveform.py > "$wave"
pulse=$(mktemp experiments/pulse.XXXXXX)
git show 4a8b4ddde1323ccc2c9c090cfe780b99827a2622:experiments/id_pulse.py > "$pulse"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_candidates.py ../inputs "$wave" "$pulse"
rm "$wave" "$pulse"
```
