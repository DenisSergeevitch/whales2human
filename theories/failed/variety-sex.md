# One female crossed the coda variety cutoff in twelve days

T-605 · @Waland2 with OpenAI Codex · [#605](https://github.com/DenisSergeevitch/whales2human/pull/605)
· [Plan and decision log](../../experiments/variety-sex-plan.md)
· [Replay](../../experiments/README.md#t-605-coda-variety-and-sex)

**Coda variety was an unreliable guide to sex here.** A fixed rule
put Fork, an adult female, on different sides of its cutoff on two
recording dates. In a [separate family](#mother-and-daughter), a
mother and her daughter both crossed it. Giving less varied callers
more influence nearly doubled the error in predicting another
whale's second click. [Knife opened quickly all 12 times](#same-recipient-and-opening)
after two young callers, even when either opened slowly. Retire
that forecast. The broader sex question remains inconclusive.

## The same whale on different days

Pick two of one whale's typed codas without replacement. Call the
fraction of pairs with different types **D**. The [original rule](https://github.com/Waland2/whales2human/blob/9b38b3db02a8895ccb4a1bf5e86b6cacba070dfc/experiments/variety-sex-plan.md)
requires ten typed calls and predicts male above .5. We tested it
first on two historical families. The clearest counterexample came in
a [later check](https://github.com/Waland2/whales2human/commit/a950a65efe688a2f13924d7c543315d7a0a27bc9)
on different recordings from the Dominica Sperm Whale Project.

| March 2015 | Wearer and field sex | Typed / credited | Different / all pairs | D | Predicted sex |
| --- | --- | ---: | ---: | ---: | --- |
| 19 · 078c | Tweak, male | 20/22 | 123/190 | .647 | male |
| 19 · 078a | Fork, female | 61/69 | 493/1,830 | .269 | female |
| 26 · 085a | Fork, female | 189/196 | 6,727/17,766 | .379 | female |
| 31 · 090a | Pinchy, female | 130/141 | 3,236/8,385 | .386 | female |
| 31 · 090b | Fork, female | 32/41 | 334/496 | .673 | male |

On March 19, **52 of Fork's 61 calls shared one type**. Even taking
all nine other calls and just 23 of those 52 gives at most 232 different
pairs out of 496 (.468). Every possible 32-call subset stays below .5.
On March 31, her four type counts were 13, 13, 3 and 3. Giving all
nine excluded calls to one leading type still gives 505/820 (.616).
Conversely, assigning eight entirely new types on March 19 gives at most
.430 on all 69. Neither sample size alone nor selectively returning
excluded rows explains this switch. Sampling different activities or
misattributing retained calls still could.

**What distinction matters?** Count clicks alone and the switch goes
away (.268 → .333). [After seeing the counts](https://github.com/Waland2/whales2human/commit/684999b3267d0cdd487385a6b4442d7509645248),
we split just the five-click calls by whether the second click came
within 180 ms, the pace rule used below. On March 19 none of 52
five-click calls opened quickly. On March 31, 13 did and 13 did
not. That split alone adds 13 × 13 = 169 different pairs, moving
165/496 to 334/496. Even [without using the catalogue's type or NOISE labels](https://github.com/Waland2/whales2human/commit/5548039d63237fdc3d32bba3264472490c5efdd2),
the timing split puts Fork at .420, .413 and .673 on the three dates.

These [post hoc bounds](https://github.com/Waland2/whales2human/commit/b2cec874ad7ea84c63932607a77a0effb713bbf3)
and the middle date followed the two-date check. Count Fork once.
[Tønnesen et al., S196T](../../SOURCES.md#s196t-tag-inventory) identify
the wearers. Tweak, the only male here, was a juvenile. His mother
Pinchy and Fork both occur in the historical sample. Use
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) wearer
credits and types. Drop eight disputed credits on each side on March 31,
two mismatches for Pinchy and one unresolved record for Fork against
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment).
The other exclusions are untyped calls. Requiring matching S01 dialogue
wearer marks and cutting 30 s before suspected tag release lost no
further calls. These reannotations share recordings. None of the
tagged calls entered the second-click test below.

## Mother and daughter

We [added two families](https://github.com/Waland2/whales2human/commit/4229fc24d64bb3d303f5942c7dc495ef9b31ab41)
after the original test. On 5 February 2009 in a single recording
([S01](../../SOURCES.md#s01-dominica-dialogues) keys 42–71), every
call attributed to Fruit Salad was type 4R2. Every call attributed
to her daughter Soursop was 1+1+3. The two females used different
types but each had D zero. Five years later the same rule classified
**both as male**.

| Whale | 2009 typed | 16 April 2014 typed | Different pairs | D in 2014 | Consecutive samples above .5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fruit Salad (5720) | 12 | 25 | 227/300 | .757 | 14/14 of size 12 |
| Soursop (5719) | 15 | 32 | 383/496 | .772 | 18/18 of size 15 |

From 49 and 34 credited April calls drop three and two untyped calls.
Before the release screen D was .763 and .772. Requiring the same
dialogue match and [release screen](../../experiments/dive.py) as for
Fork removed 21 late calls on the mother's tag. Even counting clicks
alone gave .757 and .591 on the retained calls.

[After seeing the change](https://github.com/Waland2/whales2human/commit/6d5c18ecce1acd078da7dce1384577670f525f29),
we took every consecutive window of retained calls in time order,
including windows spanning sections. Lowest D was .530 and .562.
Of all possible subsets of those sizes, 5,194,025/5,200,300 and
565,715,118/565,722,720 exceeded .5. The overlapping selections give
no independent trials. **Sampling context matters.** Dropping the
mother's first section (15 calls, D .733) left ten with D .467.
The daughter's D stayed above .5 dropping any one of five sections.
Age, equipment, activity and attribution all could differ across years.
The [field records](../../SOURCES.md#s605f-family-records) disagree
about Soursop's birth year. We have no exact age match.

**Could the three anonymous calls in 2009 hide the same variety?**
The recorder caught one more 4R2 and two more 1+1+3. Assigning these freely
gives D at most .264 for the mother and .125 for the daughter.
[Allow credit errors too](https://github.com/Waland2/whales2human/commit/bd74278dbc331838acf5dd5328b24475fc34ec82).
Among all allocations to either whale or neither, keeping at least
ten calls each, crossing .5 takes at least six of 27 named calls
changed or removed for the mother, ten for the daughter and ten for
both together. For example, swap four calls each way and give another
two of the mother's calls and the anonymous 4R2 to her daughter.
Their type counts become (6, 4) and (7, 11). Both cross. This bound
assumes fixed types and cannot account for missing calls.

## Is the marker specific to sex?

[#27](https://github.com/DenisSergeevitch/whales2human/pull/27)
tested variety as a life-stage marker. Most young whales there were male.
We used the [#196](https://github.com/DenisSergeevitch/whales2human/pull/196)
roster, with sex and age from [Gero](../../SOURCES.md#s27g-gero-thesis),
[Konrad](../../SOURCES.md#s27k-konrad-thesis) and
[the unit F study](../../SOURCES.md#s196f-unit-f). Score one D per
whale. Males ranked higher on **9/13 within-family pairs**, 6/10 in F
and 3/3 in U. The cutoff got 3/3 males but only 3/8 females right.
Mean recall across sexes was .688, below the planned .75.

* Reassign whole whales' sex labels within family keeping counts.
  **21/84** assignments ranked as well or better. Keeping stage too
  leaves just two assignments, one as good. Calling every young whale
  male gives .938 mean recall here. All three males were young.
* Only U has a young female. Spoon, a male calf, scored .766 and
  Canopener, a juvenile female, .574. Both were classified male.
  Their order survived dropping any one recording. In their only
  shared recording with two typed calls apiece or more (S01 keys
  starting at 3453), the gap was .044 and stayed positive after
  dropping any one typed call. This is one pair of different ages.
* Removing one whale gave ranks from 6/10 to 9/11. Removing one
  date gave 9/13 to 9/11. Averaging D across dates with two or more
  typed calls raised the rank to 11/13 (7/84 assignments). In 20
  comparisons within 14 recordings males scored higher 12 times,
  lower six times and tied twice. The same whales recur.
* [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers)
  supply recording IDs and an alternative classification. That also
  gave 9/13, as did expected richness in ten calls. Even choosing the
  threshold and a common draw size from 2 to 17 after seeing sex gave
  at most .875 mean recall. Within-whale histories also change.
  Male 5727 had D zero through February 2005 and .591 overall.

From 4,930 historical S01 rows remove 3,291 anonymous, 20 nonstandard
IDs, 462 outside the roster and four disputed (780, 799, 3381, 3386).
Keep 1,153 calls with 6,264 clicks on 30 dates in 53 recordings from
2005–10. All 11 whales qualify after excluding 100 NOISE labels for
variety. Repetition within dates matters. For female 5722, only
1,779/6,562 within-date pairs differ, versus 17,746/31,941 across
dates. Pooling takes her above the cutoff.

**Additional historical controls.** In families A and J, 407 calls
from six whales lost two disputed credits (2280, 2295), leaving
405 calls on nine dates in 21 recordings, 400 typed. The cutoff
misclassified Jocasta (.618) and Sophocles (.654). Laius (.026),
Oedipus (.059) and both A whales were below it. The female label for
Oedipus is [inferred](../../SOURCES.md#s605f-family-records).
Excluding that whale leaves two errors in five.

Subtract each mother's historical D from her offspring's. Three sons
gave +.205 (Thumb), −.122 (Scar) and +.222 (Spoon). The daughters
gave zero (Soursop) and −.559 (Oedipus). Scar scored lower relative
to his mother than Soursop did to hers. That reversal held with
[S82R](../../SOURCES.md#s82r-recording-identifiers) types and averaging
over recordings with at least two typed calls each (−.623 over three
recordings vs zero in one). The five pairs span four social units.
They cannot isolate sex from age and family.

## Three counts for one juvenile

The strongest apparent sex signal came from an earlier account of
the **same 2005 family**. We [recounted](https://github.com/Waland2/whales2human/commit/fedd5de0bd19e4cdeba9fdb49a410190b778c077)
two [published classifications](../../SOURCES.md#s605h-historical-classifications).
Compare the six whales also represented in 2005 in [S01](../../SOURCES.md#s01-dominica-dialogues).
Scar (5727) was a juvenile male. Mysterio (5561) was an adult female.

| Account | Male higher on shared whales | Scar D (calls) | Mysterio D (calls) | Wrong at .5 on shared whales |
| --- | ---: | ---: | ---: | --- |
| Schulz Fig. 3.1 | 8/8 | .753 (22) | .556 (62) | 5560, 5561 |
| Antunes Table 3.1 | 6/8 | .592 (16) | .595 (62) | 5130, 5560, 5561 |
| S01, 2005 | 5/8 | .056 (36) | .040 (50) | 5560, 5727 |

Including female 5563 gave **10/10** and **7/10** in the two earlier
accounts. Both misclassified her. Of 21 ways to assign two male labels,
one and six respectively did as well. The only two young whales were
the males. Holding stage fixed leaves no alternative assignment.

**Can missing calls alone explain Scar's switch?** In S01, 35 of
39 calls are 1+1+3, one is 7i and three are untyped. Even giving
all three new types, any 16 calls contain at least 12 of one type.
Thus D ≤ 1 − 66/120 = .450. For 22 calls, D ≤ 1 − 153/231 = .338.
Neither earlier result is attainable by subsampling this pool with
the retained labels. Selection outside this pool, attribution or
classification could all differ.

On January 26, Antunes Table 3.2 lists eight regular five-click calls
for Scar. S01 has eight, all 1+1+3 (keys 762–769), and just one other
five-click call that day, credited to 5703. There is no call-level
crosswalk. [Checking the intervals](https://github.com/Waland2/whales2human/commit/66cfe96d20c63184fd19d5ca584d67d3e454bfd8)
shows what one category can hide. On January 23, click three fell
**62.2–75.7%** of the way through Scar's 20 five-click calls. On
January 26 it fell at **58.6–61.4%**. In all 28 both initial gaps
exceeded both final gaps. S01 gave all 28 the same type.

Across F and U, measure variety by the average absolute difference
in that fraction between two five-click calls, including NOISE.
Nine whales had ten such calls (5563 and 5722 fell short). Males
ranked higher on 7/9 pairs both pooled and using only within-recording
call pairs. In both cases 7/40 label allocations did as well,
1/2 preserving stage. The age problem remains.

## What did the second whale do next?

The hypothesis was that female callers provide a steadier rhythm
to follow. At B's first click, predict whether B clicks again within
180 ms, conditional on an annotated second click. A is the immediately
preceding start in the same audio fragment. A must have started within
two seconds and its second click must have arrived at the recorder at
least 100 ms before B started. This tests B's continuation only.

Let H be B's fraction of quick openings on earlier dates, adding one
quick and one slow example. Let X be 1 for a quick A opening and 0
otherwise. Move H toward X by **(1−D)/2** using only A's earlier
dates. Fixed moves a quarter of the way in the very same situation.
These weights use D directly, without assigning sex to a new caller.
All forecasts use the same turns. Brier error is squared error on
the probability, lower is better. Average within date, then equally
across dates.

| Date | Quick / turns | H | Fixed | Variety |
| --- | ---: | ---: | ---: | ---: |
| 2005 Feb 3 | 4/5 | .175837 | .289334 | .431193 |
| 2005 Feb 7 | 0/1 | .002268 | .081633 | .038097 |
| 2010 Feb 11 | 27/32 | .121105 | .144315 | .128417 |
| 2010 Mar 4 | 0/4 | .000262 | .000147 | .000151 |
| Development 2005 | 4/6 | .089052 | .185483 | .234645 |
| [Frozen](https://github.com/Waland2/whales2human/commit/579ee24ffc373eb167e174df15f05b77af41dac4) 2010 | 27/36 | .060683 | .072231 | .064284 |
| **All** | **31/42** | **.074868** | **.128857** | **.149465** |

Variety improved on H in 22 turns but lost heavily on February 3.
Earlier typed calls for both 5727 (male, 28 calls) and 5561 (female,
24 calls) were all of one type. D was zero for both, even using S82R.
In S01 **822 → 840**, 5561's second click came after 199.4 ms.
Following that slow opening cut 5560's chance of a quick one from
.532 to .266. Her second click came after **111 ms**. All four marks
had nearby peaks. The same adjustment helped on **819 → 857**, cutting
.053 to .026 ahead of a slow second click.

* The planned failure condition was no improvement over H or fixed
  at sufficient coverage. Error exceeded H on both eras and by
  .01434–.09950 omitting one date, .00171–.09950 omitting one whale
  in either role. Relative to fixed the result flips without February 3.
  Using only the first turn per fragment gave .149624 vs H .076686.
  Equal turns gave .150096 vs .113282. S82R variety gave .149420.
  Using counts alone gave .189008, splitting fives by pace .154079
  and including untyped histories in that split .146712 on the
  same turns. Corresponding male ranks were 7, 10 and 10 out of 13.
* Follow high variety more instead, error .121908. Move halfway only
  for known females, .194385, or only adults, .191324. Use A's earlier
  rate at fixed weight, .108118. Rotate X within caller and date.
  3,112/10,000 including the observation did at least as well. Only
  two of nine blocks could change, both on February 11. Exact count
  45/144. This tests alignment weakly.
* Could another weighting rescue the rule? Even allowing **any**
  nonincreasing weight in [0, .5] as a function of D, the best weight
  on all eight observed levels was zero. To check, sort by D. For
  every prefix ending at a distinct value, sum 2(H−Y)(X−H) with
  date weights, where Y is B's quick indicator. All eight sums were
  positive (.09654 to .12384). Any allowed weight is a nonnegative
  sum of prefix steps. The linear part of the error change therefore
  cannot help, and the remaining part is squared. Exhaustive pooling
  agreed. This bound is sample-specific. Without February 3 an optimal
  curve saves .000130 over H, still below the .002 target.

**Could the older classifications rescue February 3?** Keep all five
turns and change only D. With dated [Antunes](../../SOURCES.md#s605h-historical-classifications)
counts from before that day, plus any subset of the undated calls,
Scar's D ranges from .527 to .590 and Mysterio's from .522 to .708.
Across 64 possible count combinations, Brier error **.245631–.283449**
beat fixed .289334 but always lost to H .175837. Both callers are
above the sex cutoff throughout. This is a sensitivity using published
summaries. Even the numbers of calls differ. Schulz Table 6.1 lists
one Scar, 21 Mysterio and 18 Pinchy calls for 020302. The corresponding
[workbook](../../SOURCES.md#s82r-recording-identifiers) recording has
2, 27 and 25. We cannot say which Scar turn was included.

## Same recipient and opening

[Hold the date, recording, B and A's quick or slow opening fixed](https://github.com/Waland2/whales2human/commit/fedd5de0bd19e4cdeba9fdb49a410190b778c077).
Does B match A more often when A is female? Five groups have both
sexes, covering 25 of the 42 turns. Here are all of them. Each cell
gives A's name, earlier D and the fraction of matches.

| Date and B | A pace | Female A | Male A | Median B gap in ms after female / male |
| --- | --- | --- | --- | ---: |
| 2005 Feb 3 · Pinchy | slow | Mysterio .000 · 0/3 | Scar .000 · 0/1 | 111 / 99.1 |
| 2010 Feb 11 · Knife | slow | Canopener .581 · 0/2 | Spoon .771 · 0/5 | 90.2 / 89.1 |
| 2010 Feb 11 · Knife | quick | Canopener .581 · 1/1 | Spoon .771 · 4/4 | 89.8 / 84.55 |
| 2010 Feb 11 · Canopener | quick | Knife .339 · 3/3 | Spoon .771 · 3/3 | 81.8 / 86.7 |
| 2010 Mar 4 · Fingers | slow | Mysterio .502 · 2/2 | Scar .544 · 1/1 | 345.05 / 240.4 |

**Every difference was zero.** Across five callers, four recipients
and three dates, neither sign appears, including after any date
deletion. The female had lower D in four groups, but only the fourth
row separates the callers at .5. B's opening class never varied
within a row. Knife opened quickly on all 12 turns after two young
callers, even after seven slow cues. Spoon was a calf and Canopener
a juvenile. No exact age match. Requiring four [peaks](#how-much-of-this-can-we-hear)
leaves only Pinchy after 820 → 833, 822 → 840 and 818 → 871.
Removing that last contested B2 leaves no mixed-sex comparison.
These ties cannot establish that B ignores sex.

**Could the timing cutoff hide a gain?** [Predict the actual gap](https://github.com/Waland2/whales2human/commit/8e4e78a3441daeed4ba368011a0d99f03dc8608f)
using B's median on prior dates and the same steps toward A's gap.
“Female” moves halfway for a known female A, otherwise stays at
the median. Mean absolute error in ms, equal dates, lower is better.

| Turns | B median | Fixed | Variety | Female |
| --- | ---: | ---: | ---: | ---: |
| All 42 | 61.91 | 51.46 | 68.84 | 41.44 |
| Matched 25 | 27.16 | 45.99 | 57.09 | 38.89 |
| Knife's 12 | 4.13 | 27.31 | 17.54 | 20.34 |
| Four with peaks | 6.05 | 44.21 | 85.63 | 33.96 |

On all turns variety lost to fixed after dropping any date. On
matched turns it always lost to history under those deletions.
The apparent gain for known sex over history depends on **one turn**
on February 7. In 881 → 874 A opened in 31.7 ms, B in 249.3 ms.
A half-step toward A changed the prediction from 391.7 to 211.7 ms,
reducing error by 104.8 ms. That single turn weighs as much as the
32 on February 11. Without
it, female gave 42.73 ms vs history 35.07, fixed 51.14 and variety
62.91. All these comparisons reuse the original turns.

## Same caller, different recipients

The [follow-up](https://github.com/Waland2/whales2human/commit/9e6c5617a532450e0a814d98aebc903a217872ff)
kept family J separate. Only **five** turns qualified, all on 3 May
2008 in four fragments. Each time Oedipus opened slowly, with D zero
on 19 earlier calls. The very same adjustment helped three times with
Laius and hurt twice with Jocasta, the caller's mother.

| S01 keys A → B | B | Chance of quick from B history | With variety | B's opening |
| --- | --- | ---: | ---: | ---: |
| 1935 → 1928, 1937 → 1929, 1938 → 1930 | Laius | .053 | .026 | All slow |
| 1945 → 1923, 1946 → 1927 | Jocasta | .875 | .438 | Both quick |

For 1945 → 1923, the gaps were 256.2 and 90.4 ms. Brier error on
the five turns was **.126978 vs .007912 for history and .048201
for fixed**. The cue never varied, so rotation changed nothing.
Dropping Oedipus leaves no turns. This is inconclusive even for
within-sex prediction. It misses the minimum of 12 turns on three
dates and tells us nothing about differences between sexes.

Of 147 indexed J calls (750 clicks), 68 lacked a clip, 54 started a
fragment, one failed the credit or distinct-caller screen, seven
failed timing and 12 lacked history. No B2 clashes. An independent
recount matched all five turns, but none passed all four peak checks
below, even scanning shifts. Keep these as annotation examples only.

**Does B's most recent pace help?** A [post hoc check](https://github.com/Waland2/whales2human/commit/703448f21f7174d88bfe7ef9f52b17290b4e0c6e)
averaged H with B's latest earlier quick indicator if both opening
clicks had arrived in the same fragment. Only six original turns and
one J turn allowed this. Across the original 42 turns the new baseline
gave .067437, fixed .120378 and variety .142415. Variety still lost
to history dropping each date and on the six turns alone (.287772
vs .113297). On the five J turns it gave .126874 vs .007497.

## How much of this can we hear?

The [#486 index](../../SOURCES.md#s535l-clip-links) links the catalogue
to [Paradise et al., S07](../../SOURCES.md#s07-wham-clips) by duration
and shared samples. Of 579 original F/U rows (3,123 clicks), 64 lacked a mapped
clip and 305 started a fragment. Exclude two ties, 102 same or
unresolved callers, 48 timing failures, four competing marks and 12
without history. All remaining B calls had second marks. Eight whales,
33 fragments, 42 turns. Nine calls serve in both roles across turns.
No independence across turns assumed.

A separate calculation rebuilt relative times from identical audio
samples and gaps from S82R. All 42 pairings and probabilities matched.
Only **four**, all on February 3, passed the displaced peak check for
A1, A2 and B1. Those four also passed B2 (.404287 vs H .165020).
One of them, 818 → 871, has a competing mark near B2. Removing it
from the full sample gives .142738 vs H .072164. Lengths matched for
all 328 mapped clips in the four scored files. Offsets chosen on other
fragments found no more four-peak turns, even searching all shifts
from −300 to +300 ms in 1 ms steps on the scored fragments themselves.

The [field assignments](../../SOURCES.md#s82r-recording-identifiers)
can use photo IDs and pulses within clicks. We lack event-level tracks.
A peak can be a different caller or an echo. A missing peak is ambiguous.
Clip selection uses eventual duration. The forecast is retrospective
given these links and published types. We cannot establish an arrival
at B, a response, or control movement and shared activity. These
recordings overlap [#535](https://github.com/DenisSergeevitch/whales2human/pull/535),
which tested the third click, and [T-82](later-repertoire.md), which
tested a later day. There is no independent replication.

**Next test.** Record the same recipient with independently located,
age-matched males and females on multiple dates in several families.
Match activity and B's recent pace. Test whether variation between
sexes exceeds variation across days for the same whale before using
it to forecast the next click.
