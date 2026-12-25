# Do steady calls favour a compromise between two tempos?

T-1007 · [#1007](https://github.com/DenisSergeevitch/whales2human/pull/1007)
· @weals-theater with OpenAI Codex · exploratory · 21 December 2026

[Plan](https://github.com/weals-theater/whales2human/commit/19707bd1c4b3e43c6bdd8383af5770684bbe4613)
· [Replay](../../experiments/README.md#tempo-midpoints)
· [Check](../../experiments/tempo_midpoint_check.py)

**None of the 34 May opening gaps came closer to the geometric
mean of the two previous openings than to both originals.** Fifteen
of 80 did on earlier dates. Adding the stability of the intervening
call increased the error of predicting that advantage in every panel.
All 16 planned versions failed transfer. These recordings were used
in [#990](https://github.com/DenisSergeevitch/whales2human/pull/990).
We test interval size here. Shifting the start of a call does not
change this outcome if the calls remain eligible.

## Measurement

Use a prior wearer call P, the next local other role A and the
next marked wearer return B. At A end predict the advantage of
a compromise gap. If x and y are log opening gaps of P and A
and z the log opening gap of B, compute

    G = min(|z−x|, |z−y|) − |z−(x+y)/2|

Positive means the geometric mean of P and A beats both originals.
Either endpoint is a strong rival. Their nearer endpoint is known
only at scoring. We forecast G without choosing a winning endpoint
in advance. G reaches −|x−y|/2 outside the interval between x and y,
and is positive only inside its central half. In particular, G≤0
does not prove that B copied either tempo.

Replace the P and A opening together by the closing, shortest or
longest gap. For each of these four anchors take any of the same
four locations in B. Add to history the **negative** average
absolute log distance from the chosen A gap to its other gaps.
Larger means steadier. We expect a positive coefficient.

## Sample

Take consecutive starts from a single REC containing an underscore
in [S19A](../../SOURCES.md#s19a-retagged-deployment) or one
[S04](../../SOURCES.md#s04-may-recordings) worksheet. For each
S19A date choose the tag with most valid known wearer rows with
underscore, breaking ties lexically. P and B share positive ID
excluding 9999, role 1, focal 1. A has ID 0, role 2, focal 0.
Use May focal flags 1,0,1. Require unique starts, at least three
clicks, every interval ≥10 ms, P ending before A start, A ending
at least 50 ms before B and successive starts at most 30 s apart.
Reject same-length matches on another tag that day with every gap
within a strict 2 ms, comparing wearers only in S19A and any roles
in May. Exclude sw140b_Coda_27 and sw143a_Coda_8. Keep days with
at least two triples. Test also greedily keeping only disjoint
triples in T-990 order (earliest B start in S19A, sheet then B
start in May).

| Sequential screen | Earlier | May |
|---|---:|---:|
| Candidate triples | 1942 | 704 |
| Disputed sheets | 0 | 112 |
| Poor quality or possible copy | 155 | 11 |
| Wrong roles | 1485 | 501 |
| History | 127 | 16 |
| A end gate | 95 | 30 |
| Retained | 80 | 34 |

These 114 triples share 300 calls in 49 recordings. The disjoint
selection has 84 triples. Complete annotations condition all
inferences. A marked return is neither a silence measurement nor
an independently identified listener. Propagation and other
unmarked calls could change the attribution and the gap estimates.

## Comparison

History H has log gap count, log duration, first and last log
gaps, mean and population standard deviation of log gaps for
P and A, log onset separation, log P end to A start, x, y and
|x−y|. Natural logs in seconds. Add only the stability cue for C.
Train ridge 10 with free intercept and training population scaling.
Withhold each earlier date. Train on the earlier dates for
each May test separately. Clip all predictions to ±|x−y|/2.

Compare absolute error with equal date weights. M predicts the
training median, Z zero, E the lower bound (B exactly repeats
either endpoint) and D averages losses over all other cue values
from the same date. D is a retrospective negative control, which
can create impossible combinations. The baseline already knows
some measures of variation. The cue tests additional information
for this fixed model.

Require 30 earlier cases on five dates with joint variation and
eight nonmodal values of cue and target, plus ten varying cases
per May day in the sense of ≥10 and both measures nonconstant.
A nonpositive mean slope or no gain over any comparator in a
supported panel fails transfer. For a pass require ≥1% over every
control throughout, positive earlier omission and lower 95%
percentile bounds from 9,999 fixed-loss date resamples (seed 4801)
and gains over H in all disjoint panels. This is an exploratory
family without multiplicity adjustment.

| First × first | H | C | M | Z | E | D |
|---|---:|---:|---:|---:|---:|---:|
| Earlier | .054183 | .055496 | .182868 | .205875 | .053867 | .055544 |
| May 20 | .108841 | .112036 | .388333 | .435255 | .024550 | .111871 |
| May 23 | .083174 | .087064 | .361578 | .393903 | .059046 | .087136 |

The primary gain over H has date interval [−.003700, .000517].
Omitting any single date gives −.001789 to −.000313. The cue
improves five dates of twelve. Removing all shared calls gives
H/C .057840/.058682, .093146/.094135 and .082203/.083692.
On sw143a_Coda_7 rows 24–26, G was −1.77058. H predicted −1.58680
and C moved further away to −1.56683. In the one secondary pass
on May 20 (shortest × longest), C gave .049398 versus H .050325
but the error rose to .162555 against H .159588 on May 23.

## All 16 contrasts

Cells give H/C to five decimals and the number of positive G
values among 80, 18 and 16. Every May 23 contrast failed. The
second script independently selects the same rows, calculates
G as a triangle with a flat floor and uses dual ridge. Daily
losses and slopes agree within 1e−10, including after thinning.
The initial clipping implementation stopped on mismatched vector
lengths before the first date score. Clipping now operates only
on held cases. No rule changed. A new test needs fresh, independently
assigned speakers and a model of the tendency to repeat one gap.

| Anchor × response | Earlier | May 20 | May 23 |
|---|---|---|---|
| first × first | 0.05418/0.05550 · 15 | 0.10884/0.11204 · 0 | 0.08317/0.08706 · 0 |
| first × last | 0.10532/0.10611 · 14 | 0.31865/0.31618 · 4 | 0.21971/0.21846 · 3 |
| first × min | 0.08156/0.08277 · 14 | 0.28576/0.28291 · 2 | 0.21173/0.21103 · 4 |
| first × max | 0.07128/0.07310 · 17 | 0.12822/0.12991 · 2 | 0.07695/0.07947 · 2 |
| last × first | 0.05227/0.05292 · 6 | 0.04997/0.05161 · 0 | 0.12770/0.13137 · 1 |
| last × last | 0.02908/0.02889 · 5 | 0.07846/0.07817 · 3 | 0.04338/0.04297 · 0 |
| last × min | 0.04355/0.04329 · 8 | 0.07486/0.07563 · 2 | 0.12919/0.12737 · 2 |
| last × max | 0.04258/0.04374 · 5 | 0.02450/0.02487 · 1 | 0.12805/0.12930 · 1 |
| min × first | 0.05114/0.05153 · 12 | 0.07132/0.06991 · 0 | 0.19386/0.19898 · 1 |
| min × last | 0.04121/0.04140 · 6 | 0.08036/0.08047 · 1 | 0.06705/0.07161 · 1 |
| min × min | 0.07678/0.07714 · 12 | 0.07543/0.07461 · 1 | 0.10064/0.10162 · 0 |
| min × max | 0.04785/0.04885 · 4 | 0.05033/0.04940 · 1 | 0.15959/0.16256 · 1 |
| max × first | 0.07736/0.07786 · 14 | 0.15872/0.15875 · 1 | 0.12426/0.12397 · 1 |
| max × last | 0.10658/0.10483 · 7 | 0.26291/0.26456 · 2 | 0.16116/0.17136 · 3 |
| max × min | 0.10552/0.10288 · 8 | 0.27292/0.27079 · 3 | 0.11129/0.12307 · 3 |
| max × max | 0.05571/0.05609 · 15 | 0.08809/0.08747 · 0 | 0.08720/0.08824 · 3 |
