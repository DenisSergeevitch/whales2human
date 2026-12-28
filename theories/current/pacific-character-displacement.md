# T-3545 · Do clans recorded at the same Pacific place sound more different, or more alike?

**Neither is shown.** Clans recorded at the same place, mostly the Galápagos, lean towards being more alike than clans recorded apart: tempo −0.062 (p = .142), rhythm −0.0150 (p = .108). The plan asked for p below .01.
**Two of the three planned controls shrink this lean. The third makes it stronger:** without the Galápagos, tempo is −0.191 (p = .004) and rhythm −0.0189 (p = .220).
**That stronger tempo result stays open, not confirmed.** With recordings of one clan, place and year kept together, p is .030 (.083 from the centre of the shuffles), and with the gap between recording years matched it is −0.055 with ties averaged (p = .19, .18 from the centre) and −0.095 by the planned tie rule (p = .27, .009 from the centre). These checks were added after scoring.

[#3545](https://github.com/DenisSergeevitch/whales2human/pull/3545) · @lebedevilya with Antigravity, corrected with an AI agent · 26 December 2026, revised 27 December after a review · exploratory, a catalogue used here many times · [plan, committed before the score](../../experiments/pacific-character-displacement/plan.md) · [report with all tables](../../experiments/pacific-character-displacement/report.md) · registered verdict `NULL_OR_MIXED`

## The idea

If clans mark who they are, they might sound more different where they meet. If they copy each other, or share conditions, they might sound more alike there. In [S02](../../SOURCES.md#s02-pacific-codas) we compare repertoires of two clans within one click count, 4 to 8. The score is the distance between two clans recorded at the same place, minus the distance between the same two clans recorded at different places. **Below zero means more alike at the same place.** Tempo is the mean log gap between clicks. Rhythm is the share of each gap in the coda. Chance comes from dealing the places out again inside each clan, 999 times.

## Planned result

17,453 eligible codas; 16,888 of them in the 185 repertoires and 72 groups scored (a group is one clan, place and year). Seven clans, 95 groups of clan pair and click count.

| Run | Pairs, same place / different places | Tempo (p) | Rhythm (p) | Lean |
| --- | ---: | ---: | ---: | --- |
| **Main score** | 10,670 / 21,234 | **−0.0624 (.142)** | **−0.0150 (.108)** | More alike, not significant |
| Gap between recording years matched | 9,155 matched | −0.0050 (.954) | +0.0044 (.781) | Smaller. See below for p |
| Without the Galápagos | 245 / 4,301 | −0.1911 (.004) | −0.0189 (.220) | **Stronger** |
| Only coda types that several clans use | 1,721 / 4,533 | −0.0091 (.558) | +0.0085 (.095) | Smaller |

**This is mostly a result about the Galápagos.** They give 10,421 of the 10,670 same-place pairs (97.7%). The rest: northern Chile 119, Tonga 60, Ecuador 37, Papua New Guinea 17, Peru 10, and 2 each at `MNP`, `MID` and `KIR`.

**The same place does not mean the same time.** 6,270 same-place pairs are more than 10 years apart. We do not know that these whales met.

## Added after scoring

None of this was in the plan, and none of it changes the verdict.

- **The p of .954 says little.** In that run the shuffles do not centre on zero. Their mean tempo is +0.0413 (SD 0.026), so the observed −0.0050 lies 1.78 SD below it. The planned rule for ties, the first pair in the sorted list, decided 7,741 of 9,155 matches and used only 539 different pairs, one of them 369 times.
- "p from the centre" below measures the distance from the mean of the shuffles instead of from zero.

| Run | Shuffled | Tempo | mean of shuffles | p | p from the centre | Rhythm | p | p from the centre |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Year gap matched, planned ties | Repertoires | −0.0050 | +0.0413 | .954 | .068 | +0.0044 | .781 | .478 |
| Year gap matched, ties averaged | Repertoires | −0.0164 | −0.0019 | .457 | .501 | −0.0017 | .757 | .798 |
| Without the Galápagos, year gap matched, planned ties | Repertoires | −0.0951 | +0.0556 | .270 | .009 | +0.0035 | .809 | .990 |
| Without the Galápagos, year gap matched, ties averaged | Repertoires | −0.0551 | +0.0014 | .192 | .181 | +0.0082 | .491 | .372 |
| Main score | Whole groups | −0.0624 | −0.0093 | .304 | .416 | −0.0150 | .242 | .371 |
| Without the Galápagos | Whole groups | −0.1911 | −0.0492 | .030 | .083 | −0.0189 | .335 | .608 |

- **Recording days are not independent.** The 185 repertoires come from 72 groups of one clan, place and year (82 from 46 without the Galápagos). "Whole groups" keeps each group together. The tempo p then goes from .142 to .304, and without the Galápagos from .004 to .030.
- **Why is the lean stronger without the Galápagos?** There, same-place pairs were recorded 1.3 years apart on average and other pairs 8.7. Matching that gap shrinks tempo from −0.191 to −0.055 with ties averaged. So the closer recording years may explain part of it. The planned tie rule leaves −0.095, with p = .009 from the centre, but rests on 68 different pairs.

## Known before

- **Leitão et al. 2025** report that clans sharing more space make their non-identity codas in a more similar style. [#1314](neighbour-style.md) got p = .32 with the seven clans as the unit, and no clear copying near a neighbour. Weak copying would be missed.
- **Hersh et al. 2022**, who published this catalogue, report that clans sharing more space use each other's identity codas less ([entry](../../LITERATURE.md)). [#1334](identity-near.md) found this unresolved at the places where clans meet, p = .22.
- [#1730](foreign-accent.md) asked if a clan moves towards a neighbour after meeting it. Undetermined, 3.8% of the way, p = .24.

**What this adds:** the same two clans at one recording place and at different ones, within one click count, for tempo and rhythm apart. It finds no answer to the question either. It shows how much the answer depends on the Galápagos, on the years of recording and on the days counted as independent.

## Limits

- **Clans were named from their codas** ([T-2419](clan-name-leak.md)). A repertoire that had become like its neighbour could have been given the neighbour's name.
- The bootstrap intervals in the report are probably too narrow, because they draw repertoires of one group as if they were independent.
- In tempo all six pairs with the Rapa Nui clan (`RI`) lean towards alike (−0.13 to −0.26), and three with Short (`SH`) lean most the other way (+0.12 to +0.17). This only describes the table. The spread over clan pairs has p = .063 for tempo and .036 for rhythm, or .364 and .160 with whole groups shuffled, *added after scoring*.
- Most codas of June 1992 to April 1993 were timed in steps of 12.5 ms ([#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399), open). Without them tempo is −0.0659, p = .154, *added after scoring*.
- No callers are known, and the recorders were not calibrated.

**What would settle it:** groups known from photographs, two clans recorded at one place in the same season and apart in the same years, with the same equipment, at several places outside the Galápagos.

## Source

Hersh, Gero, Rendell, Cantor, Weilgart and colleagues, with the Pacific field teams ([S02](../../SOURCES.md#s02-pacific-codas)). No rows are published here. [How to repeat](../../experiments/README.md#t-3545--clans-recorded-at-the-same-pacific-place).
