# Stereo agreement retains 46 nominal matches but fails the singleton comparison

The two channels agreed on **64 proposals in 57 of 215 clips**. Of these pairs, 46 matched the inferred anchor on both channels and 18 matched on neither. Across the 215 clips, either channel matched in 52 and both matched in 46. Requiring agreement discarded three matches per channel. No reversed interval pattern matched.

The [planned test](id-bandcopy-lineagree-plan.md) **failed**. Agreement raised the nominal matching fraction relative to all screened proposals in every REC omission. Its advantage over keeping just clips with one proposal on the right channel was unstable on the first eligible crop per overlap component.

| Rule | Clips issuing / 215 | Matches / proposals | First crops issuing / 147 | First matches / proposals |
|---|---:|---:|---:|---:|
| Left |71|49/85|59|42/73|
| Right |71|49/82|53|39/63|
| Left singleton |57|38/57|45|31/45|
| Right singleton |60|41/60|43|31/43|
| Agreed pairs |57|46/64|47|39/54|
| Exactly one agreed pair |50|40/50|40|33/40|
| Both singleton and agree |44|35/44|35|28/35|

On all crops, 71.9% of agreed proposals matched versus 66.7% and 68.3% for left and right singletons. Both contrasts remained positive in all ten REC omissions. On first crops, 39/54 (72.22%) barely exceeded 31/43 (72.09%) for right singletons. Omitting REC suffix 4333 gave 39/54 versus 31/42. Omitting 7223 gave 31/46 versus 23/33. One omission (6945) removed no first crop. The first-crop set stayed fixed throughout. Agreement retained all 39 right-channel matches there. Requiring exactly one agreed pair further reduced them to 33.

## Scope and replay

Exploratory #3306 audit for @alitsvin with Codex. [Edge sensitivity](id-centre-strictedge.md) established the individual channel results after line extension. Here pair completed screened proposals without consulting the anchors. Require equal count and every ordered detection within 192 samples at 96 kHz. Keep both original time vectors. The two sides gave the same anchor outcome on every paired proposal. Matches are against the [inferred anchor](id-bandnull-strictstereo.md) of that crop. Other outputs could be genuine signals. These fractions measure agreement with one nominal pattern per selected crop, without identifying a caller or establishing detector precision.

Use Python, NumPy, SciPy, xlrd and soundfile. Supply the published files from #3306 explicitly.

```sh
d=experiments
python -IB experiments/id-bandcopy-lineagree.py ../inputs "$d/id-centre-strictedge.py" "$d/id-bandnull-strictstereo.py" "$d/id-centre-strictagree.py"
```

[Code](id-bandcopy-lineagree.py) verifies the three scripts by digest, uses their checked inputs and reproduces both channels' screened, singleton and first-crop totals. [Channel aggregates](id-bandcopy-lineagree.csv) and [pair counts](id-bandcopy-lineagree-pairs.csv) include each REC and its omission. Empty fractions indicate no proposals.

[S07](../SOURCES.md#s07-wham-clips), Paradise et al. and the Dominica Sperm Whale Project, and [S19A](../SOURCES.md#s19a-retagged-deployment) on one reused sw061b day, March 2, 2015. The detector follows @yesetsissenov's comparison and @storozhukkk's timing screen. Independent recordings with documented crop alignment are needed for transfer.
