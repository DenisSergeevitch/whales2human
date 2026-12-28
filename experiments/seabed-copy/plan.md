# Plan: does a whale's click tell what the sea floor is made of?

25 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6). The idea is @Tenischev's: a click and its echo are one wave, and what it bounced off has changed the second one. One number for the waves, one for the sea floor, an equation in between, forecasts first, and only then a look at what is known. [The waves](../echo-and-waves/plan.md) came first. This is the sea floor.

**Written before any map, sample or description of the sea floor at these places was opened.** All values from sound are public with this plan. So are the forecasts.

## The idea, step by step

1. The microphone hangs 10 m above the sea floor. So it hears every click twice within a few thousandths of a second: straight, and off the bottom. We call the second one the copy.
2. **When the copy comes tells the angle.** A whale straight above sends it 13.3 ms late, one far away hardly late at all: delay = 13.3 ms x sine of the angle.
3. **How high the copy is, and which way up, tells the bottom.** Rock and sand carry sound faster than water. They are a mirror for flat sound, and at steep angles they still send back a third to a half of its height.
4. Soft mud is the odd one. It is heavier than water but carries sound a little slower. The equation then says: at flat angles the copy comes back **upside down**. At one angle, somewhere around 10 to 15 degrees, **nothing** comes back. At steeper angles a little comes back, a twentieth of the height, the **right way up**. Neither sand nor rock does this.
5. A whale that swims past tries one angle after the other. So a single whale can draw a piece of the curve.

## The equation

    R = (r sin a - g) / (r sin a + g)          g² = (1/n)² (1 - i d)² - cos² a

a is the angle to the bottom, r how heavy the bottom is and n how fast it carries sound, both over the water, d its loss. The size of R is the height of the copy over that of the click, its angle tells which way up it is. This is Rayleigh's formula for a flat loose bottom. r, n and d go together with the size of the grains. The handbook of the Applied Physics Laboratory in Seattle has them for each size ([as printed by Sternlicht and de Moustier 2003](https://scholars.unh.edu/ccom/982), appendix A). So **one number is left for the bottom, its grain size.** Rock also carries shear waves and has a longer formula. [equation.py](equation.py) has both, [equation.txt](equation.txt) the curves.

Height of the copy over the click, by the equation:

| Bottom | 6 degrees | 13 | 25 | 45 | In words |
| --- | --- | --- | --- | --- | --- |
| Clay | .31 upside down | .08 upside down | .02 right way up | .05 right way up | almost nothing at steep angles, turns over |
| Medium silt | .25 upside down | .05, sideways | .04 right way up | .06 right way up | the same |
| Coarse silt | .63 | .34 | .15 | .11 | between the two |
| Fine sand | .95 | .91 | .73 | .29 | a mirror up to about 25 degrees |
| Coarse sand | .98 | .97 | .96 | .62 | a mirror up to about 35 degrees |
| Limestone, basalt | .99 | .98 | .92 to .99 | .50 to .97 | a mirror, and turned the other way than sand |

A real bottom is not a flat plate. Bumps take away from the height and smear it over the next milliseconds, layers add copies of their own. So we also take all that comes within 2.5 ms.

Has this been done before? The reflection of sound off the sea floor is an old tool, with ships' sound ([Holland 2002](https://pure.psu.edu/en/publications/geoacoustic-inversion-for-fine-grained-sediments/) reads speed and weight of mud from the angle at which nothing comes back). We found nobody who did it with the clicks of sperm whales.

## What is measured, from sound alone

**Sound.** Gulf of Mexico: 82 of the 87 encounters of our [Gulf test](../gulf-fast-start/plan.md), the four-minute windows with loud whales. Pacific: 107 recordings of 37.5 to 75 minutes from ten places of NOAA's network at full quality (doi 10.25921/69ge-bc95), chosen because a quick look found loud clicks in them, half of them to have more whales at places with few. [recordings.csv](recordings.csv) lists all, [moorings.csv](moorings.csv) the places.

1. **Keep** ([keep_clicks.py](keep_clicks.py)). For every click of 28 dB or more over the noise: how like the click is the sound in the 20 ms after it? This gives a number for each delay, 1 at the click itself. A copy makes a peak there, as high as the copy is over the click ([likeness.py](likeness.py)).
2. **One whale at a time** ([whales.py](whales.py)). Whales are told apart by the echo off the sea surface, 25 to 1,000 ms after the click. A click counts for a whale if its echo is there. Some clicks of others pass by chance. The same test at twelve wrong delays tells how many, and minutes in which half or more pass by chance are left out.
3. **What two neighbouring clicks have in common** ([pairs.py](pairs.py)). This step made the bottom visible. The likeness of two clicks at most 3 s apart is multiplied, delay by delay, and averaged over all pairs of a minute. Noise is different each time and drops out. So do the clicks of other whales. The copy off the bottom stays, even off a rough bottom, as the whale has hardly moved. The result is the energy that comes back at each delay, as a share of the click's own.
4. **The way of the copy** ([way.py](way.py)). As the whale swims, the copy moves by up to a third of a millisecond a minute. The way that collects most over all minutes of a whale is taken, if it goes no faster than a whale can swim. What stays at one delay is the whale's own: the later pulses of its click. They are taken off.
5. **The first return** ([first_return.py](first_return.py)). A layer under the sea floor sends a copy as well, a little later. So along the way we look back for the earliest peak that has a fifth of the energy of the highest. Its height, which way up it is, and all that comes within 2.5 ms after it go into [steps.csv](steps.csv), for every whale and every step of the angle with three minutes or more (undivided, see the next section).

## Does this measure what it should?

- **Copies laid in by hand** ([laid_in.txt](laid_in.txt)): copies of 3 to 25% of the click's height, put into real clicks 14 to 19 ms after them, where no bottom can be, and moving. In the Gulf the program finds 97 of 100, and measures .77 of the height that was put in, because a whale's clicks are not all alike. So every height is divided by .77. In the Pacific it finds 68%. The misses have reasons: at Pearl and Hermes B and in one recording of Saipan the true copy reaches into that span, and one recording of Pearl and Hermes A finds none, but it gave no value either.
- **Where nothing can be** ([nothing_there.txt](nothing_there.txt)): between 13.7 and 19.3 ms the same search finds a way of score 2 or more for 4% of 364 whales, between .9 and 6.5 ms for 39%.
- **A second program** ([second_program.txt](second_program.txt)) works on the plain mean of a minute's clicks and joins straight lines to paths. Its first version saw the copy upside down in 107 of 130 clear cases under 12 degrees. The clean version runs while this is published, and its table is added when it is done. No forecast hangs on it.
- **The microphone's height** is 10 m for every recorder in NOAA's tables. At Pearl and Hermes B the copy comes up to 19.3 ms late, and 10 m allow only 13.3. We take 14.5 m there. This was read from the sound.

**How the rules were chosen:** while looking at the sound, not at any map. The first look was at 9 encounters of the Gulf and showed a line that moves, first upside down and then the right way up. Then came the pairs of clicks, then the rule for the first return. The equation's curves were computed before the heights were measured. But three repairs came when we had already seen heights beside the curves: how a whale's own clicks are counted (step 2), a delay axis that had been 1.3% too short, and what counts as a first return (step 5). **So the heights lying near a curve is no blind test. The maps are.**

## What the sound says

Height of the copy over that of the click, divided by .77, the share that the laid-in copies say is kept. In brackets 90% ranges, by drawing the recordings again and again. n counts whales, once for each step of the angle.

| Place, depth in m | Whales | Flat, under 12 degrees | Upside down there | Middle | Steep, 22 or more | With all that follows in 2.5 ms | Upside down there | In words |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1, 1,413 | 32 | .13 (.10 to .16) | 15 of 21 | .09 (.06 to .12) | .07 (.03 to .09) | .09 | 0 of 4 | turns over, as mud does |
| S1 moved, 2,148 | 24 | - | - | .01 (n 1) | .05 (.03 to .05) | .05 | 3 of 19 | little, the right way up |
| S3, 712 | 21 | .16 (.13 to .19) | 16 of 18 | .09 (.06 to .14) | .03 (n 2) | .05 | 1 of 1 | upside down where flat, hardly anything where steep |
| S3 moved, 1,375 | 72 | .20 (.15 to .27) | 11 of 13 | .11 (.08 to .13) | .07 (.05 to .08) | .14 | 11 of 28 | turns over, with much from below |
| S6, 685 | 52 | .17 (.15 to .19) | 18 of 21 | .11 (.09 to .15) | .04 (.03 to .06) | .11 | 2 of 7 | turns over, as mud does |
| S9, 1,067 | 44 | .22 (.17 to .25) | 17 of 21 | .14 (.12 to .17) | .08 (.04 to .09) | .18 | 2 of 9 | turns over, a little stronger than the others |
| S9 moved, 1,526 | 6 | .20 (n 1) | 1 of 1 | - | .04 (.03 to .04) | .06 | 1 of 6 | as mud, few whales |
| Pearl and Hermes B, 1,081 to 1,173 | 23 | .23 (n 2) | 2 of 2 | .23 (.09 to .25) | .29 (.17 to .36) | .33 | 8 of 13 | strong at all angles, upside down where neither mud nor sand can be |
| Saipan, 700 to 786 | 31 | - | - | .20 (.06 to .35) | .21 (.18 to .26) | .27 | 10 of 16 | the same, a bit weaker |
| Kona, 630 to 730 | 10 | .04 (n 1) | - | .02 (n 1) | .12 (.11 to .29) | .36 | 6 of 6 | weak first return, a lot right after it, always upside down |
| Pearl and Hermes A, 752 to 783 | 11 | .19 (n 2) | - | .13 (.10 to .36) | .08 (.03 to .10) | .09 | 1 of 2 | between mud and silt, few whales |
| Wake, 800 to 935 | 18 | .12 (.06 to .13) | 2 of 2 | .04 (.04 to .20) | .05 (.02 to .09) | .09 | 1 of 5 | as little as the Gulf |
| Kauai, 717 to 720 | 2 | - | - | .09 (n 2) | .06 (n 1) | .09 | - | two whales only |
| Tinian, 1,000 | 1 | - | - | - | .04 (n 1) | .05 | 1 of 1 | one whale only |

**How to read it.** The first row says: at S1, where the sound came in flatter than 12 degrees, .13 of the click's height came back, and in 15 of 21 clear cases upside down. At 22 degrees or more it was .07, always the right way up. That is what the equation draws for mud. The last column puts it in words.

![Heights against the angle, with the curves of the equation](heights.png)

**What we can say without any map:**

- **The copy turns over in the Gulf.** Under 12 degrees it is upside down in 78 of 95 clear cases, at 22 degrees or more the right way up in 54 of 74. If whole recordings are turned over by lot, a split like this does not come up once in a million tries. This is the mark of a bottom in which sound is slower than in the water. Neither sand nor rock has it.
- **Places differ.** At steep angles Pearl and Hermes B sends back .29 of the click's height, Saipan .21, Kona .12 and with what follows .36, the seven places of the Gulf .03 to .08. **Wake sends back .05, as little as the Gulf.** The recorders of the two seas are not the same, but every height is a ratio within one recording, so the microphone cancels out.
- **The mud of the Gulf in numbers** ([mud.txt](mud.txt)). Nothing comes back at 11 degrees (10 to 19). The equation ties speed and weight together there: if the mud is 1.3 to 1.45 times as heavy as water, sound is 1.3 to 2.1% slower in it than in the water just above. The heights alone would make the mud lighter than that, 1.02 to 1.12 times. Our waves are 6 to 50 cm long, so they see the skin of the mud first, where it is mostly water.
- **Layers** ([layers.txt](layers.txt)). Sound that goes into the ground comes back later. At S3 moved about a third of the energy of the first return comes from each of several layers in the first 4 m. At S1 moved a tenth comes from 8 m down. At Saipan nothing below the first return stands out. This is a sketch, not a test.

## The forecasts

The words follow from the equation by a rule. **Rock** if at 22 degrees or more the copy is upside down more often than not, and all that comes back within 2.5 ms is a quarter of the click's height or more. **Sand** if it is the right way up and the first return .15 or more. **Soft** if less comes back.

| Rank by the height at steep angles | Place | Height | Forecast | Why, and how sure |
| --- | --- | --- | --- | --- |
| 1 | Pearl and Hermes B | .290 | **Rock**, such as limestone | .29 is far above mud. Upside down in 8 of 13 at steep angles, where sand is the right way up. Sure of hard, less of rock |
| 2 | Saipan | .209 | **Rock**, or a rough hard bottom | .21, upside down in 10 of 16. Fairly sure of hard |
| 3 | Kona | .122 | **Rock**, very rough | a weak first return but .36 with what follows, upside down in all 6. Two or three big males gave most of it. Fairly sure |
| 4 | Pearl and Hermes A | .078 | **Soft**, coarse silt or a thin cover of sand at most | weaker than its neighbour B at the same angles. Few whales, not sure |
| 5 | S9 | .077 | **Soft**, the firmest of the Gulf | turns over at 9 degrees. Sure |
| 6 | S1 | .071 | **Soft**, mud | turns over at 10 degrees. Sure |
| 7 | S3 moved | .066 | **Soft**, mud in layers | turns over at 12 degrees, much comes back from the first 5 m below. Sure |
| 8 | S1 moved | .045 | **Soft**, mud with a layer about 8 m down | .05, the right way up in 16 of 19. Sure |
| 9 | Wake | .045 | **Soft**, ooze or mud, although it is the flank of an island | .05 at steep angles, six times weaker than Pearl and Hermes B. The bold one |
| 10 | S6 | .044 | **Soft**, mud | turns over at 14 degrees. Sure |
| 11 | S9 moved | .036 | **Soft**, mud | .04, the right way up in 5 of 6. Fairly sure, few whales |
| 12 | S3 | .033 | **Soft**, mud | upside down in 16 of 18 at flat angles. Sure |
| not counted | Kauai | .065 | soft | two whales |
| not counted | Tinian | .041 | soft | one whale |

**How to read it.** Row 1 says: at Pearl and Hermes B .29 of the click's height comes back at steep angles, more than anywhere else, so we say rock there. The last column says why, and how much we would bet on it.

## The known sea floor, and how it will be read

Fixed now, before opening anything. For each place, the first of these that has something:

1. **Samples of the bottom** from public collections of cores and grabs, with a grain size or a description: within 25 km, at a depth that differs by less than 30%, the nearest ten at most. We will try NOAA's grain sizes, its index of sea floor samples (IMLGS) and Deck41, and usSEABED of the US Geological Survey.
2. **What cameras saw.** NOAA's database of deep-sea corals notes the ground at many of its records: within 10 km, same rule for the depth. Corals like hard ground, so this source leans to rock. We say so where it decides.
3. **World maps** of the kind of sea floor or of the grain size, at the place itself: Diesing 2020, Dutkiewicz and others 2015.
4. **Papers** that describe the bottom at the recorder or on the same slope.

Where more than one speaks, all are shown. The first one decides. Each place gets a **known word**: soft (mud, silt, ooze; grains of phi 4 or more), sand (-1 to 4) or rock (bedrock, boulders, gravel, reef), by the median of its samples or by what is named most.

## The test

A place counts if at least three whales and five steps gave a value. That holds for twelve: the seven of the Gulf, Pearl and Hermes A and B, Saipan, Kona and Wake.

1. **Does the sound rank the places rightly?** Rank correlation between the height at steep angles (22 degrees or more) and how hard the bottom is known to be (soft 1, sand 2, rock 3; where grain sizes exist, the size decides within a word). p by giving the places each other's bottom by lot, one-sided. **Yes** if p is .05 or less. **No** if not and the correlation is below .3. Else **undecided**.
2. **Is the word right?** For how many places is the forecast's word the known one? Mud under the Gulf and harder ground beside islands is what anyone would guess without a whale. So we also count the guess "Gulf soft, islands hard". The sound only earns something where it beats this guess.
3. **Are the numbers right?** For the mud of the Gulf the turn-over gives how fast sound is in it, if its weight is known. This is set beside measured cores of the slope.
4. **Layers.** Where the sound shows a layer some metres down, do records of the upper sea floor show one?

Only 1 decides. With so few places 2 to 4 are descriptions.

**What we expect:** a yes to 1. The seven places of the Gulf are easy, and Pearl and Hermes B, Saipan and Kona likely. **Wake is the bold forecast**, and after it Pearl and Hermes A: they lie beside islands, and the sound calls them soft.

## What the answer would mean

**A yes** gives the second of the two numbers of the idea: the echo tells the sea, the copy tells the ground. Then a click, its copy and its echo can be written as one model with the wind and the bottom as its only free numbers. And a whale seen with both can be placed: the copy gives the angle, the echo the distance and the depth.

**A no** would mean that something else sets the height of the copy, most likely the roughness and the slope of the ground right below the recorder, which no map shows.

**After it:** does looking for click, copy and echo together find more whales at the same number of false finds?

## Added on 25 December 2026, 10:44 UTC

**The comparison by the rules above is done.** It stands on the result page. The samples and photos at the islands lie 2 to 10 km from the recorders, and the ground of an island's flank changes over shorter distances than that. So the forecasts have been compared with the neighborhood, not with the spot.

**One extra look, written down before it is opened.** It is not part of the test. The Pacific Islands Benthic Habitat Mapping Center in Hawaii has maps from ship sonar around many of these islands: hard or soft bottom, and how strongly the bottom sends the ship's sound back. Their cells are 2 to 60 m wide.

- For each recorder beside an island: the share of hard cells within 250 m. More than half is hard, less is soft.
- Where there is only the strength of the ship's sound: the mean within 250 m against all cells of the same map whose depth differs by less than 30%. Above their median is hard, below is soft. Both ways count a place only if at least ten cells are filled.
- The sound of the whales says hard for Pearl and Hermes B, Saipan and Kona, and soft for Wake and Pearl and Hermes A.
- **Wake's place.** The archive lists 166.31 E for the recorder. That is a slip: [Baumann-Pickering and others 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3899217) give 166° 41' E for the same recorder, and 166.317 is 167 less .683. We take 166.683, 166.693 and 166.695 E for the three deployments.

## Added on 25 December 2026, 10:55 UTC

**Kona, written down before it is opened.** That center has no such map for the coast of Kona, and Kona is the place that decides the test one way or the other. The same institute has another one, the [backscatter synthesis of the Main Hawaiian Islands](https://www.soest.hawaii.edu/HMRG/multibeam/backscatter.php) with cells of 60 m. It covers Kona and Kauai. The same rule is used: the mean within 250 m against the median of all cells of the map whose depth differs by less than 30%. Kauai has no forecast, so only its word is noted.

What has been seen by now:

- Pearl and Hermes A and B: both spots send the ship's sound back a little weaker than the median of their depth.
- Wake and Saipan: the strength maps end before the recorders.

This stays outside the test. Its result is undecided by the rule fixed above, and nothing found here changes that.

## Added on 25 December 2026, 11:20 UTC

**The whale's own second pulse.** @Tenischev circled dots in the picture that lie off the curve and asked what they are. Some of them are not the sea floor. A sperm whale's click bounces once inside its head, so a second pulse leaves the whale 2 to 5 ms after the first. In our heights this looks like a copy off the bottom at 9 to 22 degrees. Step 4 above was meant to take such lines off. It did not always.

So every step gets a second look ([second_pulse.py](second_pulse.py)). The bottom's copy moves while the whale swims. The second pulse stays at its delay. We take the minutes in which the way of the copy is .45 ms or more away from the step. If its delay still holds a quarter of its energy there, or a peak in half of these minutes, the step is called *mixed*. If there are fewer than three such minutes, and the delay is one at which second pulses lie, it is called *cannot tell*.

**This rule was made after the heights had been seen and compared.** So the count of the plan stays the one that decides. The count without these steps stands beside it on the result page.

**Which way up, a new check** ([signs.txt](signs.txt)): copies of a known sign were laid into real clicks where the bottom cannot be. All 697 readings with a sure sign came back the right way. So noise does not turn a copy over.

**Corrections to what stands above.** The note on Kona says 10:55 UTC, it went online at 10:52. It says that Kauai has no forecast. Kauai has one that does not count, soft. The clean version of the second program has run: under 12 degrees it sees the copy upside down in 104 of 131 clear cases, at 22 degrees or more the right way up in 17 and upside down in 13. So it confirms the flat part of the curve and not the steep one.

## Added on 25 December 2026, 11:33 UTC

**Every sample gets a reason.** @Tenischev asked for this: the first picture shows 301 samples of the Gulf, and a later one showed only the 106 with a sure sign. So now all are drawn at their old spots, and each belongs to one group ([figure_places.py](figure_places.py), [every_sample.csv](every_sample.csv)). The groups never look at the side on which a sample lies, except to part *on the line* from *off the line*. The counts of the Gulf stand once more with nothing left out ([places.txt](places.txt)).

**Why so many signs cannot be read** ([one_or_two.py](one_or_two.py), [one_or_two.txt](one_or_two.txt)). If one sound alone comes back, it has the shape of the click. Copies laid in by hand do, one copy of the click explains 98% of their energy or more. We expect less for the real ones, and least where the sign cannot be read. The numbers: 74% where the sign is sure, 69% where it is in between, 61% where fewer than three minutes stand out.

**A wrong sentence above.** "Neither sand nor rock has it", said of a copy that turns over. By our own table sand turns a copy over as well, near 14 degrees, and limestone near 30. What sets mud apart is the turn together with the height: the Gulf sends back .17 of the click at flat angles and .05 at steep ones, sand and rock .9 and .2 or more. No forecast changes, as those rest on the height first.

*Note of 15:11 UTC, 25 December 2026, after the maintainer's review:* the page had said that the mud of the Gulf shows clearly. That is taken back. Two places known as rock send back as little as the Gulf, the second program does not confirm the steep part, and the pattern had been seen before the forecasts. It is consistent with mud and does not identify it. [recordings.csv](recordings.csv) now has size and MD5 of each of the 107 Pacific files, as the bucket gives them.

*Note of 19:18 UTC, 25 December 2026, after [@GusevV1987's second reading of Kona](https://github.com/DenisSergeevitch/whales2human/pull/2959#issuecomment-8073887561).* Their run of our programs gave 11 steep steps at Kona and ours 12. Ours, run again, give the same rows. The reader begins each piece of sound up to a quarter of a second before the second asked for, and the minutes count from there. So we cut all 107 island recordings exactly ([exact_cut.py](exact_cut.py)) and did everything again, with no other change: Kona has 9 steep steps, and the test gives +.31, p = .184, without the second pulse +.41, p = .107 ([compare_exact.txt](compare_exact.txt)). The count of this plan keeps its vote, and the verdict is the same. But +.51 with p = .055 is no near miss. The page also says now that the ten whales of Kona are ten tracks and perhaps three animals.

*Note of 21:30 UTC, 25 December 2026, after the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/2959#pullrequestreview-6510373877).* The note above says that a piece of sound begins up to a quarter of a second early, the table of the page says up to half a second. We measured it on every second piece of the 107 island recordings, 268 pieces: 0 to .50 s early, .24 s in the middle, half of them between .20 and .27 s. So half a second is the limit and a quarter the usual case. The page and exact_cut.py say this now. No count changes.

*Note of 11:03 UTC, 26 December 2026: a second slip, and the count read again.* In a second reading of [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069) @GusevV1987 found a fault in our click finder, on which this test stands as well. `_energy` in whale.py adds the squares of the sound up in a running sum of 32 bits. After a very loud moment an error of rounding stays in it until the piece of sound ends. Then the noise is read too low or too high, and with it how far each click stands over it. So we read all 189 recordings again with a sum of 64 bits ([mended_sum.py](mended_sum.py)), those of the islands also with each piece cut exactly ([exact_cut.py](exact_cut.py)). The levels of the Gulf, from which the lines of surface echoes come, are read with the mended sum too. Nothing else is changed: the same recordings and windows, the same programs, rules and constants.

- **Clicks** ([clicks_mended.csv](clicks_mended.csv)): in 164 of the 189 recordings the mended sum changes their number by less than 3 in 100. In four, 76 to 83 of 100 fall away, as the noise had been read too low: S1 moved on 26 July 2019, Pearl and Hermes A on 2 June 2010, Saipan on 12 August 2012 and on 6 March 2013.
- **Rows** ([steps_mended.csv](steps_mended.csv)): 431 and not 427, 311 of the Gulf and not 317.
- **The test** ([compare_mended.txt](compare_mended.txt)): +.15, p = .341. Without the steps that may be the whale's own second pulse +.26, p = .230. **By the rule above both are a no.** With only the sum mended and the pieces cut as before ([compare_sum.txt](compare_sum.txt)): +.36, p = .141, undecided, and +.15, p = .341, a no.
- **The Gulf** ([places_mended.txt](places_mended.txt), [mud_mended.txt](mud_mended.txt)): 161 of 225 samples on the side of mud, before 161 of 226. The copy turns over at 20 degrees (10 to 27) and not at 11 (9 to 21), without the second pulse.
- **The controls,** all made again. Where nothing can be, a line for 5% of 368 whales, before 4% of 364 ([output](nothing_there_mended.txt)). Copies laid in by hand found in 94 of 100 cases in the Gulf and 68 in the Pacific, before 97 and 68 ([output](laid_in_mended.txt)). No sign of 714 readings turned over, before none of 697 ([output](signs_mended.txt)). The second program: 105 of 139 upside down at flat angles, at steep ones 19 the right way up and 12 upside down, before 104 of 131, 17 and 13 ([output](second_program_mended.txt)). A line that stays, the whale's own second pulse, for 262 of 289 whales of the Gulf at 3.05 ms, before 273 of 298 ([output](second_pulse_mended.txt)). One copy of the click explains 75% of the energy where the sign is sure and 68% where it is in between, before 74% and 69% ([output](one_or_two_mended.txt)). The layers below the sea floor of Kona and Pearl and Hermes A lie at other depths than before ([table](layers_mended.csv), [output](layers_mended.txt)), so they name no layer.
- **How firm is that?** [spread.py](spread.py), made after the test, draws the recordings of each place again by lot, 2,000 times ([spread.txt](spread.txt)). The first count lands between +.05 and +.67 in 90 of 100 draws, this one between -.10 and +.56. Kona, S1 and S3 have three recordings each. So the test was too small to tell a weak link from none.

**Which count is the answer?** The plan fixed the recordings, the way to measure and the rule. It did not foresee a fault in the program. The first count stays on the page as it was made. We take the mended one as our answer, as it is what the plan meant to count. It goes against what we expected: a yes.

The page is shorter since today. What it said in more detail stands word for word in [details.md](details.md).

*Note of 12:28 UTC, 26 December 2026, no new count.* We went through this plan line by line and compared what it promises with the page. Two things were missing there. Under "The known sea floor" it says that the database of corals leans to rock, and that we say so where it decides. It decides at Wake. And it says that all sources are shown where more than one speaks. They stood only in [ground.csv](ground.csv). Both now stand on the page or in [details.md](details.md). No verdict changes.
