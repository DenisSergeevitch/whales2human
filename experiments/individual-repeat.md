# Does an earlier personal rhythm predict later shape?

**Inconclusive.** Canopener accounts for 98% of the summed advantage,
based on three earlier calls on one day. The primary comparison passed
its sign checks. At the tighter tempo match both remaining callers
changed sign and their average advantage almost vanished.

@alitsvin with Codex · [Plan](individual-repeat-plan.md) frozen at
78737bbc0, contributor corrected at a2ae8cea9 before scoring.
[Replay](individual_repeat.py) with Python 3.10+ from the project root

```sh
python3 -I experiments/individual_repeat.py /path/to/DominicaCodas.csv
```

This reuses known 2005–2010 recordings from Sharma et al. (2024),
[Project CETI and DSWP, S01](../SOURCES.md#s01-dominica-dialogues).
Gero and DSWP collected and annotated the calls. The script verifies
the plan's checksum. No other recording views entered. As in
[#27](../theories/current/role-from-voice.md), “younger” names the
historical cohort, without asserting age on each date. IDN and Unit are
retrospective labels. No independent acoustic identification was possible.
Unlike [#324](../theories/current/age-direction.md) or the dispersion
analyses [#1183](https://github.com/DenisSergeevitch/whales2human/pull/1183)
and [#1188](https://github.com/DenisSergeevitch/whales2human/pull/1188),
this tests how well a caller's earlier mean predicts later individual calls.

Of 4,388 rows, 2,443 qualified by type, click count and positive gaps.
Four rows shared date and gap keys, 1,549 had unknown identity and 55
lacked a cohort label. This left 481 adult and 354 younger calls.
Conditioning on completed type and total gap duration, compare mean
gap shares from the same earlier calendar year for self and unit mate.
Every reference must match target duration within a factor of 1.10.
Average calls within reference dates then dates equally. Sum absolute
errors across four shares, then average errors equally at successive levels
of peers, reference years, target calls, dates within type, types and callers.
The replay prints dates, abstentions, both errors and refits.

| Caller | Scored / available | Test dates | Own | Peer | Peer minus own |
|---|---:|---:|---:|---:|---:|
| Scar | 91/138 | 3 | .066932 | .064316 | −.002616 |
| Oedipus | 101/130 | 5 | .048905 | .052345 | +.003440 |
| Canopener | 22/41 | 3 | .124808 | .165742 | +.040934 |
| Spoon | 0/45 | 0 | — | — | — |
| Thumb | 0/0 | 0 | — | — | — |
| Equal caller average | 214/354 | 11 | .080215 | .094134 | +.013919 |

Scar's 1+1+3 advantage on 23 March 2008 reversed on both 2010
dates. Removing each of 32 dates from both sides gave +.002674
to +.018813. Removing 24 February 2008 lost Canopener and left
two callers. Dropping Canopener alone gives +.000412. Date deletion
measures sensitivity, with overlapping histories and too few independent
callers for a population estimate.

| Separate check | Calls | Callers | Own | Peer | Difference |
|---|---:|---:|---:|---:|---:|
| Factor 1.05 | 156 | 2 | .055171 | .055380 | +.000209 |
| Same reference dates for both | 193 | 3 | .082885 | .088766 | +.005881 |
| Younger peers only | 0 | 0 | — | — | — |

Two post hoc checks separate target coverage from template changes.
Excluding Canopener as a target leaves 192/313 calls (.057919 vs
.058331). On exactly the 156 targets supported at both tolerances,
factor 1.10 gives .053026 vs .055335 (+.002309). Tightening the
reference match alone reduces that gain to +.000209. Scar goes from
+.002704 to +.006439 and Oedipus from +.001914 to −.006021.
An independent decimal calculation confirmed the primary and tighter
counts and differences.

A separate direct calculation using Canopener and Knife's 2008
5R1 references and Canopener's 2010 targets initially counted 23
matches (+.032148) before applying duplicate exclusions. Removing the
repeated key involving codaNUM2018 3386 reproduced 22 and +.040934.
At 1.05 no target could match both histories. These checks change
coverage as well as tempo or context.

Adult peers leave age and identity confounded. Recording context,
annotation and sparse templates could explain the difference. Nothing
here establishes recognition, learning or listener behavior. The next
decisive comparison needs two independently identified younger unit
mates with overlapping durations on multiple shared dates in each of
two years, freezing templates before the later recordings.
