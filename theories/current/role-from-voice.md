# T-27 · Can a whale's own codas reveal its life stage?

**Status: inconclusive.** We tested one simple number, the coda variety of a single whale. It did not meet the pre-registered bar for separating young whales from adults: the pooled AUC, which compares young whales with adults of all three units, and the within-unit shuffle of that pooled AUC fell in the inconclusive band, while the unit-held-out accuracy passed. It also did not fail outright. Our rule gives no life-stage label to any unnamed voice. PR [#27](https://github.com/DenisSergeevitch/whales2human/pull/27) · owner [@vsem-azamat](https://github.com/vsem-azamat) · [frozen plan](../../experiments/role-from-voice-plan.md) (commit [`6bc0b7d`](https://github.com/vsem-azamat/whales2human/blob/6bc0b7d825403cd7ae393957813fb515461d859e/experiments/role-from-voice-plan.md)) · [log row](../../LOG.md#contributions).

## Why ask

A sperm whale **coda** is a short, patterned burst of clicks. Researchers sort codas into named **types**. For example, `1+1+3` means two spaced clicks followed by three quick ones, and `5R1` means five evenly spaced clicks. A **social unit** is a stable family group of females and their young. A **calf** depends on its mother. A **juvenile** is older but not yet adult.

Gero, Whitehead and Rendell (2016, [doi:10.1098/rsos.150372](https://doi.org/10.1098/rsos.150372), [S27C](../../SOURCES.md#s27c-calf-repertoires)) studied nine Dominica units recorded from 2005 to 2010. In the three units where each coda could be assigned to a whale, young whales used more coda types than adults, a mean of 8.6 against 4.9. They described this as a kind of "babbling". If that difference were strong and dependable, it could label voices whose identity is unknown. The [listener track #26](https://github.com/DenisSergeevitch/whales2human/pull/26) could then ask whether a coda's effect depends on the age of the whale that hears it.

The raw count of types depends on how many codas a whale contributed and on how many days it was recorded. Young whales came from only three units. A whole unit can have a richer or poorer repertoire than another. Our test was designed to separate those effects from age.

## What we did

The data are the coda table `DominicaCodas.csv` from [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma et al. (2024), with the Dominica Sperm Whale Project. Each row is one coda, with a date, a type, a social unit and a whale number (`IDN`) where the original team identified the caller. Age classes come from Gero's 2012 PhD thesis ([S27G](../../SOURCES.md#s27g-gero-thesis), Dalhousie, handle [10222/15852](https://dal.scholaris.ca/handle/10222/15852), pp. 23–28 and 79–86) and Konrad's 2017 MSc thesis ([S27K](../../SOURCES.md#s27k-konrad-thesis), handle [10222/73515](https://dal.scholaris.ca/handle/10222/73515), Table 3.1, section 3.4 and Table 4.5). Both were fixed before scoring. The script embeds only the number, name, unit and age class of 22 whales; no thesis table is reproduced.

- **The unit is one whale in one era, never one coda.** Codas from the same whale are correlated, so each whale counts once.
- **The score is R20.** It is the expected number of different types among 20 of the whale's codas drawn at random. Codas typed `-NOISE` are removed. A whale with fewer than 20 remaining codas abstains. Rarefaction removes the advantage of simply having more codas.
- **Older era, 2005–2010.** We used the same whales as Gero et al., so this part is a reproduction on the same recordings and cannot confirm their result. To pass, three results had to hold together: an AUC of at least 0.80, a p value of 0.05 or less when age labels are shuffled within units, and a balanced accuracy of at least 0.75 when each whole unit is held out. The AUC is the chance that a random young whale scores above a random adult. As planned, it is **pooled**: it compares every young whale with every adult of the three units, so 30 of its 45 young–adult pairs compare whales from different families. The shuffle keeps each unit's number of young whales, so every shuffle also scores 30 cross-unit pairs.
- **Day guard.** The same score is computed per recording day, so that recording many days cannot create variety.
- **Later era, 2014–2016.** The cutoff fitted on older whales was frozen. It was then applied to tag wearers recorded by a different method. At least 80% of adults had to stay "adult". These rows include the six dates from 2015-04-01 on that [F04](../failed/dive-state.md) already spent; they were scored once for this different question and are not an unseen test.

**Counts.** `DominicaCodas.csv` has 8,719 rows; 600 are typed as noise and 5,705 have no identified caller (`IDN` 0). In 2005–2010, 14 labelled whales are eligible (5 young, 9 adult, all in units F, J and U). Quasimodo (17 codas) and Fruit Salad (12) abstain. Atwood and Lady Oracle have planned older-era labels but no 2005–2010 codas at all. In 2014–2016, 10 adult tag wearers and Tweak are eligible, and Lady Oracle (7 codas) abstains. Codas from IDNs without a planned label are excluded and listed by the script (for example 5719 with 49 rows, the placeholder 9999 with 47, and the pooled calf label `6070/6068` with 14).

## What we found

`python3 -I experiments/role_from_voice.py --codas "$D/S01/DominicaCodas.csv"` checks the file's SHA-256 and prints everything below. The dialogue file's hash is checked only when `--dialogues` is given; the transfer step that would read it did not run.

**Independent check.** A separate checking agent reimplemented the plan from the frozen plan text and the raw CSV before reading this script ([`role_from_voice_check.py`](../../experiments/role_from_voice_check.py)). It reproduced every number in this table and in the challenges below exactly.

| Older era, 5 young vs 9 adult whales in units F, J, U | Observed | Pass needs | Fail if |
| --- | ---: | ---: | ---: |
| Pooled AUC of R20, all 45 young–adult pairs (30 cross-unit) | **0.711** = 32/45 | ≥ 0.80 | < 0.65 |
| Shuffle of age labels within units, exact, scoring the pooled AUC | **62/360 = 0.172** | ≤ 0.05 | > 0.20 |
| Whole unit held out, balanced accuracy | **0.789** (4/5 young, 7/9 adults) | ≥ 0.75 | < 0.60 |
| Day guard, mean R10 per day | AUC **0.778**, passes | ≥ 0.70 | |
| Later era, adults staying adult under frozen cutoff 4.34 | **8/10**, passes at the boundary | ≥ 0.80 of ≥ 6 | < 0.70 |

**Verdict: inconclusive.** The older-era result missed the AUC and shuffle thresholds without reaching the failure line. The planned rule says any such combination is inconclusive. Young whales score higher on average (mean R20 4.58 against 3.40). However, a random reassignment of ages inside each unit produces a pooled AUC this large about one time in six. The pooled exact Mann–Whitney p, which ignores units, is 240/2002 = 0.12.

**What the shuffle does and does not control** (clarified in review). The within-unit shuffle keeps the family composition of the young and adult groups fixed, but it is applied to a pooled statistic. Two thirds of the pairs inside the observed AUC, and inside every shuffled AUC, compare a young whale with an adult from another unit. A family with a rich or poor repertoire therefore still moves the observed AUC, and the shuffle only asks whether that pooled value is unusual for these family sizes. This weakens the shuffle as a test of "young whales vary more than adults of their own family". The plan did not compare whales of the same unit only. The frozen verdict stays inconclusive.

**Descriptive check, revision requested in review, after the outcome was known** (printed by `--followup`). Counting only young–adult pairs inside the same unit gives **12/15 = 0.800**: F 7/8, J 1/3 (Oedipus against the three adults of unit J) and U 4/4. The 30 cross-unit pairs give 20/30 = 0.667. Under the same within-unit shuffle the same-unit share is at least 0.800 in 27 of 360 reassignments (0.075). This statistic was chosen after the data were seen, rests on 15 pairs from 14 whales and is not a test. Even read against the planned thresholds it would reach the AUC bar exactly but miss p ≤ 0.05. It does not change the verdict.

Every whale with its score is listed in the script output. The decisive misses are these:

- **Oedipus**, unit J, nursing in 2007, has the second-lowest score of all 14 whales, 1.58. In 2008, 44 of his 44 non-noise codas were `1+1+3`. Rather than babbling, he used his clan's most common type almost exclusively.
- **Pinchy and Sophocles**, both adult females, score above the cutoff with 5.09 and 5.63.
- In the later era, the adults **Fruit Salad** (5.46, one day) and **6052** (4.41, one day) score as young. **Tweak**, the only young tag wearer, about seven years old, is at the boundary with 20 codas and scores 4.00. He would be called adult. One whale cannot measure sensitivity.

## Challenges to the result

These checks were part of the plan. They are reported only and do not alter the verdict.

- **One unit drives it.** With unit J removed, the AUC is 0.917. With unit U removed, it falls to 0.571, and with unit F removed, to 0.667. Removing one whale gives a range from 0.639 without Spoon to 0.861 without Oedipus. The apparent age difference depends on which family is included.
- **The youngest records show the least variety.** In the planned strict-age version, Scar is limited to 2005, aged 8–10, and Oedipus to his nursing years 2007–2008. Their R20 values become 1.56 and 1.00, and the AUC drops to **0.533**. Scar's high overall score comes from 2008–2010, when he was older.
- **4R1.** Gero et al. reported that all calves used `4R1`. In this table, 3 of 5 young whales and 2 of 9 adults have at least one `4R1` coda. Scar and Oedipus have none. The 2016 paper defined calves differently and used coda classification from that time. This comparison does not show their observation to be wrong.
- **Days on which young whales and adults were both identified.** There were 18 such unit-days. On 11 of them a young whale and at least one adult both had at least 10 codas, giving 13 young whale-days (two days each had two young whales). The young whale used more types than the adults' mean on 8 of those 13.
- **Possible change between eras.** Four of the five adults recorded in both eras changed by more than 1 in R20. For example, Pinchy's score went from 5.09 to 3.26. In 2014–2016 the `IDN` identifies only the tagged whale. Same-day tags can assign the same coda to both wearers. The listener track found this on the `sw119a`/`sw119b` pair, which includes 6052. We did not remove these duplicate assignments because the plan did not call for it; see the sensitivity below.

**Follow-up, exploratory, added after we saw the verdict** (`--followup`). We compared each young whale's year against the adults of its own unit in that same year. This holds unit and year fixed. Of 11 young whale-years, 6 were above the adult mean, 4 below and 1 tied. The below and tied years are all four of Oedipus's years and Scar's earliest year, 2005. Thumb, a calf in 2005, was above, mostly through long `6i` to `9i` codas. Spoon, Canopener and the older Scar were also above. In these 11 whale-years the difference does not track age in a simple way; it appears to differ between individuals and families. This was examined after viewing the data. It is an idea for a new test and should not be treated as a finding.

**Sensitivity, exploratory, added after the independent check** (also printed by `--followup`). The plan assumed one `DominicaCodas` row per coda. That is false for 2014–2016: the same coda (same date, same number of clicks, every interval within 1.1 ms) appears under two tag wearers on three days. 6052 and TBB share 37 row pairs on 2014-04-29, Fork and Pinchy 8 on 2015-03-31, and Sam and TBB 6 on 2015-04-01. 36 of 6052's 57 non-noise codas are such copies. Dropping both copies of every shared coda moves 6052 from R20 4.41 (n 57) to 3.00 (n 21) and the later-era result from 8/10 to 9/10 adults kept adult under the frozen cutoff. The planned verdict does not change, because part A already decides it. 6052 and TBB are not independent units in part B.

## What this does and does not mean

- This does not show that young whales use the same repertoire as adults. Fourteen whales from three families cannot settle that question either way.
- The single variety score did not meet the bar we set before using it to label unknown voices, so no role table was written for the S01 dialogue voices. The result depends strongly on which family is included (AUC 0.571 without unit U, 0.917 without unit J) and on individuals such as Oedipus. Whether family and individual differences are larger than an age effect is a hypothesis; we did not decompose the variance.
- Coda attribution in the older years was carried out using inter-pulse matching and photo identification. If nearby whales' codas were sometimes credited to a small whale, its variety would be inflated. This cannot be tested with these files.
- Age and sex are partly confounded. Four of the five young whales are male. Canopener, a juvenile female, has a score of 4.87 and was correctly classified when her unit was held out.

## A test that could decide it

Use **new whales**. The candidates are calves and juveniles in units other than F, J and U, or the same families recorded after 2016 with identified callers. Freeze the age-within-unit comparison before scoring. Compare each young whale with adults of its own unit recorded in the same year, and follow individuals across years instead of pooling a young-versus-adult split. Our exploratory follow-up suggests that a pooled score may mainly reflect family membership and individual habits, such as Oedipus's near-exclusive `1+1+3`. A collection that has codas attributed by tag for several young whales would also test whether the attribution method creates the variety.

## How this was made

Claude (Opus 5.5) in Claude Code ran this track as a multi-agent workflow for [@vsem-azamat](https://github.com/vsem-azamat): a planning agent froze the plan, an analysis agent wrote and ran the script once, an independent checking agent reimplemented the decisive counts, and a finalizing agent wrote the records. A shared local board passed data facts between this track, the [listener track #26](https://github.com/DenisSergeevitch/whales2human/pull/26) and the [Mediterranean track #28](https://github.com/DenisSergeevitch/whales2human/pull/28). After the plan was frozen (`6bc0b7d`) we read the other tracks' board posts; the `sw119` duplicate-credit observation comes from the listener track and did not alter any planned quantity. No other track had posted a scored result before our verdict. After the maintainer's review, a revising agent confirmed the reviewer's 32/45 and 12/15 recount with both scripts, added the descriptive pair check to `--followup` and to the end of the check script, and renamed the source IDs to S27G, S27K and S27C (first written as S15, S16 and S17). The planned output is unchanged.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
