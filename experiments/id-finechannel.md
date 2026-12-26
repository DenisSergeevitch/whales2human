# Click spectra retain two of three persistent outsider errors

**The planned veto failed.** Of the 13 correct and three false offers
under [five-rule agreement](id-fineconsent.md), requiring the same name
from a six-band click spectrum kept eight correct and two false. Uniform
thinning to ten offers on that date would average 8.125 correct and 1.875
false. Repeating the check 30 ms earlier retained nothing.

All three [alignment-resistant errors](id-fineadversary.md) involve
February 3 queries labelled 5560 against February 2 references 201
(5561) and 204 (5130). Both spectral views issued a name on every
one of the six queries against this pair. Click spectra confirmed
5561 for 241 and 243. For 244 they preferred 5130, also wrong. The
earlier windows preferred 5130 on all six, including the correctly
represented 216. Thus disagreement blocked errors without recognizing
the missing name. Seven of the eight retained hits reuse query 235
and reference 31. The eighth is 216 against 203 and 206.

## Supported decisions

Cells give correct / incorrect / withheld. All spectral cutoffs use
only earlier dates and exclude shared recording components. The
two vetoes retain identical offers from agreement and the stated view.

| Panel and 2005 date | Slots | Agreement | Click veto | Earlier veto | Click alone | Earlier alone |
|---|---:|---:|---:|---:|---:|---:|
| Unmixed Feb 3 |34|13/3/18|8/2/24|0/0/34|8/24/2|0/15/19|
| Broad Feb 3 |1,683|374/0/1,309|85/0/1,598|122/0/1,561|286/381/1,016|235/623/825|
| Broad Feb 7 |70|15/0/55|0/0/70|0/0/70|12/46/12|0/0/70|

Click spectra alone issued false offers in all 21 unmixed outsider
slots and chose the wrong member three times. Broad agreement had
no observed errors to remove. The click veto lost 304 of 389 broad
hits, retaining offers on four of 21 supported queries. The earlier
veto lost 267, retaining offers on seven. Broad and unmixed overlap.

Of 3,627 broad and 69 unmixed slots, 948 and 14 on February 1,
926 and nine on February 2, and 12 further unmixed on February 3
lacked two historical query dates. The [date totals](id-finechannel-summary.csv)
include these in holds and flag them as unavailable. Both spectral
views covered all 405 detections across 81 clips used in calibration
or evaluation. The eligible historical dates are February 1 and 2
for February 3, adding February 3 for February 7.

## Limits and replay

This exploratory [plan](id-finechannel-plan.md) reuses the known
S01/S07 encounters. [#1395](id-waveform.md) supplied the bands,
[#2119](id-spectralpath.md) the earlier cut and [#1412](id-negative.md)
a precedent for background controls. The new comparison pairs both
views on the same historically calibrated outsider decisions. The
spectra use fixed original anchors. Robustness across all alignments
applies only to the earlier lag errors. Earlier sound can contain
other pulses and cannot reproduce the click propagation path.
No emitter identification follows. Independent encounters with
verified sources and simultaneous receivers would separate channel
effects from label-specific similarity.

Use Python 3.11.6 and NumPy 2.4.6. Save the [three derived inputs](id-fineminimal.md#replay)
under `../inputs/` and the 362 numbered [S07](../SOURCES.md#s07-wham-clips)
WAVs under `../inputs/S07/`. The [code](id_finechannel.py) verifies
input hashes, historical dates and counts, then writes [all slots](id-finechannel-slots.csv)
and date totals. A post-score direct Fourier matrix check reproduces
both spectral decisions on all 34 supported unmixed slots.
Credit to the Dominica Sperm Whale Project, Sharma et al. and Paradise
et al. for [S01](../SOURCES.md#s01-dominica-dialogues) catalogue
annotations and S07 audio. @alitsvin with Codex.

```sh
python3 -IB experiments/id_finechannel.py ../inputs
```

## Post-score check of query support

All 85 broad click-veto hits involve four query components flagged as mixed in the [component table](id-fineminimal.md#replay). Keeping broad decisions unchanged and counting only queries outside mixed components leaves **zero** click-veto hits, 30 earlier-window hits on two queries and 67 agreement hits on five queries. This check filters only the query after scoring. The separately calibrated unmixed panel also changes the references and calibration data, so its eight click-veto hits answer a different question. Mixed catalogue labels within a recording component do not identify which animal produced a click.
