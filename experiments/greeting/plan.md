# Plan · Are the first and last calls of an encounter special?

Frozen before the type of any call was compared with its place. Owner @boris-timofeenko.

**Idea.** Many animals open and close a meeting with signals of their own: people greet and say goodbye, dolphins exchange signature whistles when groups meet. If sperm whales do, the first calls of an encounter would be other types than those in the middle. They could be more typical of the clan, as a badge, or rarer, as a signal kept for the moment. The same holds for the last calls.

**Two explanations.** Special ends: the first or last calls of a day differ in typicality from the rest of the same day. No ends: they are drawn like any other.

## Data

- First test: [S02](../../SOURCES.md#s02-pacific-codas) Pacific in the order of `coda_number`. Second: [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean in the order of `codanum`. Both are in time order; days that look sorted by click count are left out, by the rule of [T-1459](https://github.com/DenisSergeevitch/whales2human/pull/1459) (fewer than half the shuffled steps to fewer clicks).
- Dominica 2005 to 2010 is sorted by click count and cannot be used.
- Seen so far: this order check. Length and number of clicks have no trend over a day (T-1459). Types were not compared with place.

## Measure

- A **day** is one place and date with 20 calls or more.
- **Typicality** of a call: ln of the share of its type among the calls of the same clan on *other* days, plus half a call to avoid zero. Types come from the catalogue.
- **First:** mean typicality of the first 3 calls minus the mean of the calls from the 7th to the 7th from the end. **Last:** the same for the last 3 calls.
- **Repeats:** share of steps between neighboring calls that repeat the type, among the first 6 calls and among the last 6, minus the share in the middle. A greeting could be an exchange of one type.

## Questions

G1 first typicality, G2 last typicality, G3 first repeats, G4 last repeats. Each two-sided p < .0125 in the Pacific, against 5,000 random turns of the order inside each day. A turn moves the start to another place and keeps runs of types together. Then the same sign with one-sided p < .05 in the Mediterranean.

*Special ends:* at least one question passes both. *Not seen:* none passes in the Pacific.

## Sensitivity, before the real score

At turned orders, replace each of the first 3 calls with a random type of the clan in 0, 10, 25 and 50% of cases, drawn by its frequency, and as a second case with the clan's commonest type. Report how often G1 finds it.

## Checks

A second program with ranks of typicality and the first and last 5 calls.

## What a reader may conclude

The first call *recorded* is not the first call *made*. Boats arrive in the middle of things, and recordings end when the boat leaves. A miss says little about true greetings. A hit would be striking for that reason.
