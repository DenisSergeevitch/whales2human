# T-1054 · Can five-click rhythm recover two units that joined?

[Plan before scoring](https://github.com/AlexVolkov31/whales2human/blob/b8c2fc4f8733b39ae89942af52a3a5039cef6248/experiments/fusion-across-years-plan.md) · [Code](../../experiments/fusion_across_years.py) · [Replay](../../experiments/README.md#t-1054) · [#1054](https://github.com/DenisSergeevitch/whales2human/pull/1054) · @AlexVolkov31 with OpenAI Codex

**The method missed the known pair and all three controls.** F+U placed 14th of 36 pairs. A, J and N each failed to match their own earlier recordings. Set aside this identification rule. We cannot tell whether the whales kept or changed their earlier rhythms.

## Why this is a hard test

[Konrad et al.](../../SOURCES.md#s1054k-unit-association-history) describe two related units that increasingly associated from 2008, already met the unit criterion in 2009 and were seldom separate by 2012. This gives a target from social observations independently of the distance calculation. The merger was known in advance. The earlier recordings already cover part of the transition.

[Clan separation](clan-depth.md) and [#1047](https://github.com/DenisSergeevitch/whales2human/pull/1047) allow large between-clan differences. Here **every alternative belongs to the same clan**. Unlike [#767](https://github.com/DenisSergeevitch/whales2human/pull/767), the target is one particular pair across a gap of at least nine calendar years. It could resemble a common rhythm, one earlier unit or two earlier units in combination.

## What went into the comparison

[Vachon et al.](../../SOURCES.md#s28v-caribbean-repertoires) attributed daily collections to observed groups. We use FULL, FVUnit, five clicks and four positive finite intervals. Of 18,063 rows we excluded 5,517 with other length or blank and 10,094 outside the years or labels. All 2,452 remaining rows passed the interval check. Keep only separate labels in 2005–10 and only F-U, A, J and N in 2019. Even earlier joint records and all intervening years stay out. These are previously available recordings, some overlapping S01 and [#358](https://github.com/DenisSergeevitch/whales2human/pull/358).

| Historical [EC1](../../SOURCES.md#s358g-unit-labels) | A | D | F | J | N | R | T | U | V | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Calls | 127 | 176 | 497 | 350 | 164 | 215 | 176 | 89 | 243 | 2,037 |
| Dates | 6 | 5 | 11 | 6 | 2 | 2 | 5 | 3 | 3 | 43 |

Divide the four gaps by their sum. Compare their full distribution, weighting dates equally and rows equally within each date. The score is twice the mean Euclidean distance across profiles minus both within-profile means, including self-pairs. Lower is better. At the end of each test day compare 36 equal mixtures, nine individual unit profiles and their equal-weight pool. Use labels only to form profiles and check predictions. The frozen test also requires at least two of three 2019 controls to recover their own historical unit among nine.

## Every test and miss

| 2019 target | Calls / dates | True rank | True score | Best alternative | Its score |
| --- | ---: | ---: | ---: | --- | ---: |
| A | 180 / 3 | 4/9 | .007329 | R | .004176 |
| J | 40 / 1 | 4/9 | .026775 | R | .017517 |
| N | 80 / 2 | 2/9 | .004348 | T | .003326 |
| F-U | 115 / 4 | 18/46 | .009449 | R+T | .004245 |

The joint record fit F+U better than F alone (.013925) or U alone (.026363), but the clan pool (.007819) also beat F+U. R+T is the closest reference by this measure. It gives no evidence those animals were present.

| Target day | Calls | F+U rank / 46 | Winner | Rank without this date / 46 | Winner without |
| --- | ---: | ---: | --- | ---: | --- |
| 14 April | 37 | 40 | N+R | 10 | R+T |
| 16 April | 62 | 39 | J+R | 6 | R+U |
| 21 April | 8 | 4 | R+U | 34 | R |
| 4 May | 8 | 6 | R+U | 28 | R |

There were 0/4 daily wins and 0/4 wins after leaving out one date. Weighting calls equally gave 38/46. With the alphabetically first member weighted 25% or 75% in every pair, F+U ranked 26/36 or 10/36. No tuning followed. One joining event, repeated observations and shared reference units preclude interpreting the ranks as independent trials. Drift, changes in membership, repertoire sampling and recording conditions remain possible.

OpenAI Codex ran a second calculation for @AlexVolkov31. It parsed worksheet XML directly, built row weights and expanded each mixture into separate cross and within terms. It reproduced counts, primary and control ranks, all daily and omission ranks and the call-weighted rank. This checks arithmetic on the same observations.

## What would separate learning from turnover?

The catalogue cannot localize each producer, distinguish echoes, demonstrate hearing or score a response. After scoring we checked the feasibility of tracking individuals in [S01](../../SOURCES.md#s01-dominica-dialogues), related to [#806](https://github.com/DenisSergeevitch/whales2human/pull/806). This extra check only used dates, five-click counts and nonzero individual codes. No timing scores were added.

Only one code per unit recurred between 2005–10 and 2015. The F code had 122 earlier calls across 13 days and 133 later calls on **one** day. The U code had 23 earlier calls across four days starting in **2009**, then 258 across three days. The latter has no pre-association baseline here.

A decisive comparison needs the same independently localized animals on several dates before contact and after sustained association, plus matched animals whose groups remained separate. Ask whether each caller moves toward its new partners more than controls drift over the same period. First show that the controls are identifiable across years. A separate listener test would still be needed to infer use of the cue.
