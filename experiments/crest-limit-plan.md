# Can the second click warn of a near-full-scale third click?

@weals-theater with OpenAI Codex · exploratory measurement check

The [public screen of 50](https://github.com/weals-theater/whales2human/blob/e5a65c671b2c9ad6b8cee8531f88cb177082ff3d/experiments/next-50/ac/ideas.tsv)
selected this candidate on [Gubnitsky et al. S04](../SOURCES.md#s04-may-recordings).
A smaller second-click crest factor (peak magnitude divided by root
mean square amplitude) predicted a third peak ≥.999 of digital full
scale. **This threshold does not establish converter clipping.** The
recording can be scaled, filtered or limited elsewhere. There is no
listener, identity, action or animal-level inference.

Known results before this challenge, training on one date and testing
on the other, are 13/88 positive windows on 20 May 2018 and 50/169 on
23 May. Adding log crest factor to two earlier raw peaks reduced Brier
loss from .107521 to .100479 and .181649 to .170794 respectively.
An independent waveform and least-squares replay agrees. These are
two previously examined dates. No independent third day is claimed.

[#215](https://github.com/DenisSergeevitch/whales2human/pull/215)
flagged near-full-scale samples during receiver comparisons and
[#787](https://github.com/DenisSergeevitch/whales2human/pull/787)
studied frequency balance and wearer labels. Here a flag is forecast
before the third marked window.

## Fixed sample and score

Use sw140a and sw143a only in the [May worksheets](inputs.sha256)
and corresponding [mono FLACs](may-audio.sha256), checking both
manifests and each selected file. Accept either binary role on the
first sheet, declared count matching ≥3 marks, increasing sample
times rounded to 60 kHz, all spacings ≥20 ms, and 20 ms margins before
the first and after the third mark. Evaluate one opening per row.
Eligibility uses later annotation. Windows start at their marks
and span 4 ms. Predict just after the second window, conditional on
a supplied third mark. No later amplitude enters the features.

Keep the screen's regression. Standardize each input on training
rows using population SD, leave the intercept free and add 10 times
the sum of squared slopes to the summed squared error. Clip predictions
to [0,1]. Compare mean Brier loss on each other date separately.
Show pooled counts, window errors and an independent arithmetic check.

## Try to remove the apparent gain

* Retain the two raw peak magnitudes in every model. Compare adding
  the second log crest factor against adding either the indicator
  that click two already reached .999 or its raw RMS amplitude.
  Also score just repeating that earlier indicator. Evaluate the
  original two peaks as a reference. With log peak available, log
  crest is exactly log peak minus log RMS. Do not claim a physically
  independent signal from the choice of coordinates.
* Add the second near-limit indicator, second raw RMS and the two
  preceding background RMS values measured from −16 to −6 ms before
  clicks one and two. Test whether log crest still improves this
  expanded baseline. Repeat the gain calculation on rows whose second
  click is below .999, training on the corresponding subset as well.
* Within each file count overlapping first-to-third analysis spans
  [first mark −16 ms, third mark +4 ms) across eligible rows. Select
  a maximal nonoverlapping set by earliest finishing span, breaking
  ties by worksheet row, then refit and score the alternatives.
  Show the original and expanded gains if each excerpt is omitted
  in turn, refitting affected training models. Files from a date
  are not independent deployments.

Reject a distinct predictive gain if the screen model fails to beat
any simple rival, its crest slope is nonnegative, or adding crest
to the expanded model fails on either date. Keep open if either
subset or any omitted file reverses the expanded gain, or fewer
than five positive and five negative rows remain on a test date.
Even a surviving result needs a separate acquisition chain and day.
