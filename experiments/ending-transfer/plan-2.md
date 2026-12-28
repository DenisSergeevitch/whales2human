# Second plan · The same forecast in the same sea, and the same procedure learned in each sea

@danissimov with Claude Code (Claude Fable 5.2) · written 25 December 2026, after the [first plan](plan.md) was scored and before any program read a gap of the Caribbean workbook

## What the first plan showed

The Dominica forecast **failed abroad** ([score](results/score.txt)): against the same Dominica calls without the opening it was 11.9% worse in the Pacific, 53.0% worse in the Mediterranean and 13.9% worse off Galápagos in 2023. The lines printed for scale showed something the plan had not put to a test: the same procedure, fed with calls of other dates of the same table, was 9.2%, 26.7% and 14.0% better than those calls without the opening.

That suggests a reading that can still be wrong: **the opening tells the ending, but by a local key.** Two predictions follow. Neither outcome has been computed.

## Prediction A · same sea, other years

The Dominica forecast of the first plan, unchanged (same 3,043 training calls, 32 neighbours), is scored on Eastern Caribbean calls of **other dates**.

- **Target.** Sheet `FULL` of [S28V](../../SOURCES.md#s28v-caribbean-repertoires) (Vachon, Hersh, Rendell, Gero and Whitehead 2022), SHA-256 `0fbb7f49…f63c8`: 1981 to 2020, Dominica and other islands. Eligibility and outcome as in the first plan, with `NumClicks` as the declared number.
- **Left out.** Every date (`Year`, `Month`, `Day`) on which a `REC` begins with `sw` followed by one of the 14 training tags. 96% of S19A is in this workbook, so these dates are the training calls.
- **Decision, as before.** HELD if the gain over No opening is at least 5% and over Tempo at least 2%, both lower limits above 0, better on more than half of the dates against each. FAILED if the gain over No opening is 0 or less. Otherwise UNDECIDED.
- **Fixed attempts to disprove.** (1) Without all of 2014 to 2016. (2) By era: 1981–1995 (museum tapes), 2005–2012, 2014–2018, 2019–2020 (other survey teams). (3) Dominica and other islands apart. (4) Openings moved. (5) Every call once. (6) Without calls of three clicks. If the gain over No opening is 0 or less in 1981–1995 or at the other islands, the page says "held only near the training families".

## Prediction B · the procedure, learned on the spot

For each call the forecasts are built from eligible calls of **other dates of the same table**: Local full (32 nearest in the opening), Local no opening (all of them), Local tempo (32 nearest in ln(g1 + g2)).

- **In S28V**, all dates but the training ones: HELD if Local full gains at least 5% over Local no opening and at least 2% over Local tempo, both lower limits above 0, better on more than half of the dates against each. FAILED if the gain over Local no opening is 0 or less. This is a planned test: no part of it has been seen.
- **In S02 and S782M**, only the comparison with Local tempo is new. HELD if the gain is at least 2%, the lower limit above 0 and Local full better on more than half of the dates. The gain over Local no opening is already known and is not counted as planned.
- S03 is reported.

## What I had seen of the workbook

Sheet names, column names, counts of each label (recording, unit, year, month, day, place, group, number of clicks), the list of the most frequent total durations, and one row of the side sheet `less 25` with its gaps, all printed by one shell command. No score and no forecast.

## Reading of the outcomes, fixed now

| A | B in S28V | Statement |
| --- | --- | --- |
| HELD | HELD | The opening tells the ending by a regional key: the Dominica key works in its own sea on other dates and fails abroad, and each sea has its own |
| FAILED or UNDECIDED | HELD | Each sea has a key, but 14 tag days are not enough to learn the Caribbean one, or it differs between families |
| any | not HELD | The local gains of the first plan were not a property of the procedure. No positive claim |

Whales recur in the Caribbean tables: the families of the training tags were recorded on other dates and years. "Other dates" therefore does not mean other whales. The eras and islands in the attempts to disprove are the nearest check this table allows.
