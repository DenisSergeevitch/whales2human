# Plan: which way does the lag run? Sperm whales of the Gulf of Alaska and the climate

28 December 2026, @lemonleks. This plan is public before the counts below.

[Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068) lay the monthly presence of sperm whales in the Gulf of Alaska and the Bering Sea, 2010 to 2019, beside three climate indices (PDO, ONI and NPGO). They take the same month and lags of 8 to 12 months, because an earlier study found whales up to a year after El Niño. The PDO with a lag of eight months is significant in nearly all their models: fewer whales with a high PDO. Such a lag should mean that the climate comes first. The paper does not say how the series were shifted, and the program for this step is not public. The [counts by the hour](https://doi.org/10.5061/dryad.4tmpg4fg2) and all indices are.

## What we had seen before this plan

- An adviser (GPT-6.3 Astra) had computed two numbers for the Gulf of Alaska, all sperm whales, without the paper's step that takes out the seasons: −0.574 with the PDO eight rows **later** than the whales, and −0.044 with the PDO eight rows **earlier**. The paper prints −0.55
- In Figure S7 the PDO begins with six values from −1.86 to −1.34. In Figure S10, "eight-month lag", they are missing. That is what one gets if the first eight climate values are dropped, so if the climate is taken later than the whales
- By r and p of Table S3 the lag of eight has 53 pairs, eight fewer than the 61 months of Figure S7. So rows of the table were shifted, and not months of the calendar

So we expect the answer to the first question. The plan says what would count as shown. We have not seen any number with the seasons taken out, for any other class, place or index, nor any number with the climate at the right months.

## Question 1. Which pairs did the paper use?

Three ways to pair the whales of a month with the climate, for a lag of k:

- **A, later:** the climate k rows further down the table of months with recordings
- **B, earlier:** the climate k rows further up
- **C, by the calendar:** the climate k months before, from the full series of the index, so that no month is lost

Table S3 prints r and p for many cells: place (site CB, Gulf of Alaska, all sites), class (all, Social Groups, Mid-Size, Adult Males), index and lag. First we find the rows (which months), the shares and the way to take out the seasons from Figures S6 to S8 and from the cells **without** a lag. Only then do we compute the cells with a lag.

**Rule.** A way is the paper's if its r is within 0.02 of the printed one in at least 90% of the printed cells with a lag of 8 to 12, and each other way in at most 20%. Otherwise we say that we cannot tell.

**A second look, at the points.** Each point of a panel of Figures S9 and S10 is one pair. We read the points of the panel "Inclusive, PDO" of Figure S10 from the picture and look for them among the pairs of A and of B, within 0.05 of the index and 0.02 of the presence. The same rule: 90% and 20%.

## Question 2. What does Table S3 say with the climate before the whales?

All cells by way C, lags of 0 and 8 to 12 months, r and the same plain p. We count the cells with p below 0.05 by way C and those that the paper prints, and say which sentences of the paper stand.

## Question 3. Would other years do as well?

Both series move slowly, and the plain p takes every month as new information. So we give the whales the PDO of other years: the index moved by whole years, as far as the series goes, without one year earlier and later. Three cases, all sperm whales at CB, in the Gulf of Alaska and at all sites, without a lag and with eight months of way C. Of the other years we count those whose r is at least as far from zero.

**Rule,** as in [#4580](https://github.com/DenisSergeevitch/whales2human/pull/4580): at most 5% speaks for the PDO, 20% or more does not, between them it is open. Other years overlap, so this share is no p-value.

## What we will not claim

Nothing about the main finding of the paper, that females live in the Gulf of Alaska and the Bering Sea: the lag does not touch it. And not that the climate does nothing to sperm whales.

## Outcome, 28 December, 19:47 to 20:10 UTC

**Before the lag.** From the bars of Figures S6 to S8 we took which months the rows are, from their points how the presence is counted. The way to take out the seasons we chose by the nine cells without a lag, as planned: the logarithm with 0.001 added, `stl` with `s.window = "periodic"`, before seven to ten months are lost. With the presence itself instead of its logarithm the nine cells do not come out.

**Question 1. The paper's pairs are those of way A, the climate later** ([pairs.txt](pairs.txt), [points.txt](points.txt)). Of 62 printed cells with a lag 60 come out within 0.02 by A, 1 by B, 2 by C. Of the 53 points 53 lie on pairs of A, 5 on pairs of B.

**Question 2. With the climate before the whales** 25 of all 180 cells with a lag have p below 0.05, and 9 of the 62 printed ones ([right.txt](right.txt), [table-s3-climate-first.csv](table-s3-climate-first.csv)).

**Question 3. Other years** ([years.txt](years.txt)). Same month: CB 2 of 63 and all sites 3 of 62, at most 5%, speaks for the PDO, the second just so. The Gulf 8 of 63, open. Eight months before: CB 9 of 63, open. The Gulf 25 of 63, does not. All sites 10 of 62, open.

**What changed after the first count.** We had divided the hours with whales by the pieces of five minutes with a recording and capped the share at one. A second agent, who had not seen our program, found a way that reproduces the published numbers: seconds of recording, at most one hour each, no cap, and 31 December 2012 left out. With it r and p of the nine cells come out to the last digit, and of 59 of the 62. Our first count had given 60, 1 and 2 for question 1, 24 and 8 for question 2, and for question 3 4 of 63 for all sites in the same month, so open, and 10 of 63 for CB eight months before. A third agent saw that we had read the sign for a missing month in the file of the PDO, −9.90, as a value. Without it there is one other year less in each of the three planned checks of the same month, and the counts stay. The checks of eight months before did not change. In the unplanned ones of nine to twelve months the counts for the Gulf went down by one each. All other numbers were the same.

**Not planned:** other years for lags of 9 to 12 months, eleven ways to treat the lost months and the seasons ([ways.txt](ways.txt)), and the hours with Social Groups by site and year ([groups.txt](groups.txt)).

**Put right on the same evening.** We had first tried these ways one by one, and written that the relation of eight months before is always weaker than that of the same month. An adviser crossed them. At CB, with the seasons taken out by the month of the calendar, it is not: r is −0.30 with 2 of 63 other years as good, against −0.29 with 6 of 63. So for CB both are open once the way is free. For the Gulf no way supports a lag of eight months, 21 to 52 of 63.
