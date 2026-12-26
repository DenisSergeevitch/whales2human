# T-2996 · The four-second forecast and its denominator

[Result](../../theories/failed/four-second-return.md) · @weals-theater with
OpenAI Codex · [#2996](https://github.com/DenisSergeevitch/whales2human/pull/2996)

1. [First plan](https://github.com/weals-theater/whales2human/blob/ac0b5378bf624a19b830d73e4704a3e3828281a4/experiments/four-second-return/plan.md)
   after seeing [#2992](https://github.com/DenisSergeevitch/whales2human/pull/2992)
   but before the new forecast. Compare one restart forecast through
   the next second with the same forecast plus X, a previous overlap.
2. [Additional plan](https://github.com/weals-theater/whales2human/blob/1658dea44c6bece328ddd22744fa1a77541739c5/experiments/four-second-return/support-plan.md)
   after seeing the primary outcome, counts removed by the cluster limit,
   duration support and intact-control availability. Retain the original
   fits for the missing-label bounds. Refit for the older-call control.

## Inputs

Use a private directory D outside the checkout. The project ledger links
sources, credits and reuse terms. The source data stay with their
providers. No raw timestamps or audio are redistributed. File checks use
the T-865 readers and the manifests below. Both archives have been used
before. A tag or sheet is a local unit. The date is the minimum grouping
for evaluation. No individual can be assumed distinct across dates.

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane
  Gero, Orr Paradise and Roee Diamant, retagged deployment table, aab40e2.
  Use `D/S19A/dswp-2014-2016-retagged-maor-2025.csv`. The 23 tags map
  to 14 dates. 29 April 2014 supplies no original decision.
* [S01](../../SOURCES.md#s01-dominica-dialogues), Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba
  and Jacob Andreas with Project CETI and DSWP. Use revision 7228c8e,
  `D/S01/DominicaCodas.csv`, only for the S19A date lookup. The archive
  overlaps those encounters.
* [S04](../../SOURCES.md#s04-may-recordings), Guy Gubnitsky, Yaly Mevorach,
  Shane Gero, David F. Gruber and Roee Diamant. Credit DSWP and Balaena
  crews for fieldwork, Gero and Mevorach for collection and annotation,
  Gubnitsky and Diamant for detection work. Put the 27 XLS from
  [inputs](../inputs.sha256) in `D/S04` plus the three extra views
  sw140b_Coda_19, _21 and _26 from [sensor-shape](../sensor-shape.sha256)
  for flags only. The two 140 tags share 20 May 2018. Tag 143a gives
  23 May 2018. For the three support scripts add 19 FLAC files in
  the same directory from [these hashes](../missed-codas/inputs.sha256).
  Stems are sw140a_Coda_{2,3,15,16}, sw140b_Coda_{11,12,13,14,25,27}
  and sw143a_Coda_{1 through 9}. File length derives from the FLAC
  STREAMINFO sample count and rate. No audio decoding is needed.

## Reproduce

From the repository root with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0
and xlrd 2.0.1. Use an environment where these packages are on the
isolated interpreter's path. Set D to the input directory. Avoid
optimization that skips assertions.

```sh
E=experiments/four-second-return
python3 -I "$E/score.py" "$D" | diff -u "$E/scores.txt" -
python3 -I "$E/check.py" "$D" | diff -u "$E/check.txt" -
python3 -I "$E/support.py" "$D" | diff -u "$E/support.txt" -
python3 -I "$E/challenge.py" "$D" | diff -u "$E/challenge.txt" -
python3 -I "$E/verify.py" "$D" | diff -u "$E/verify.txt" -
```

[Main](scores.txt) uses the interval builder from [T-865](../lead_placebo.py)
by @YevgeniyMovsesov, Newton steps and a polynomial in the fitted odds.
The [independent calculation](check.txt) shares the pinned source readers
and duplicate flags. It rebuilds the intervals, solves the score equations
by Levenberg–Marquardt and convolves Bernoulli distributions. A preliminary
BFGS solver failed the numerical tolerance before issuing predictions.
Both retained fits satisfy the gradient rule. Count-normalization tests
use exhaustive small examples. Neither implementation learns on May.

Expect 146/365 and 44/108. H+X minus H is −0.000346 and −0.000267 nat.
The [support test](support.txt) holds retrospective annotations fixed and
checks the effect of one extra, unlabelled mark on eligibility. Its
synthetic cases test the code, not behavior. The [broader test](challenge.txt)
and [verification](verify.txt) extend to 422 and 126 potential decisions.
At fixed predictions their most favourable mean gains are +0.002302 and
+0.003756. The support checks are descriptive, with no independent
encounters or new discovery claim.

In scores.txt, X and Z give exposed counts and Xhits and Zhits the
starts among them. Zero-count ties at the deadline and horizon are
omitted by the counter. check.txt prints them explicitly. The printed
placement gain conditions on the observed count inside each unit.
The low and high columns include unknown labels. The chronological
half diagnostic uses only scored cases. In challenge.txt the control
in the last block changes to the earlier intact overlap. Earlier
history and likelihood units stay fixed.
