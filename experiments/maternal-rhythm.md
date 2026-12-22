# Does a young caller's rhythm move closer to its mother's?

**Inconclusive. Only Scar qualifies, and the answer changes with the
comparison female and recording date.** His distance from Pinchy grew.
It grew more against Mysterio and fell against Puzzle Piece. Removing
17 February 2005 reverses both the absolute and relative maternal trends.
No caller qualifies under the stricter age labels.

@alitsvin with Codex · [Plan frozen in fa17bfe6b](maternal-rhythm-plan.md)
· [Replay](maternal_rhythm.py). This exploratory analysis uses known
recordings throughout. [#27](role-from-voice-plan.md) tested variety,
[#324](../theories/current/age-direction.md) tested the next day's type use,
[#1183](https://github.com/DenisSergeevitch/whales2human/pull/1183)
and [#1188](https://github.com/DenisSergeevitch/whales2human/pull/1188)
studied dispersion. Here the target is a particular adult's mean shape.

## Which families can answer?

[Konrad 2017, Tables 3.1 and 4.5, pp. 58 and 89](../SOURCES.md#s27k-konrad-thesis)
supports the four links below. The older [#27 assignments](role_from_voice.py)
use [Gero 2012, pp. 23–28 and 79–86](../SOURCES.md#s27g-gero-thesis).
Gero reports uncertain maternity for Canopener on p. 27. We exclude
her 41 calls. For Laius see the [family records](../SOURCES.md#s605f-family-records).
Age labels cover an era. Scar was already 8–10 in 2005.

For each type, remove every date with that young caller's type from
the adult reference pool. This keeps simultaneous recordings apart.
Use the same adult profiles at both endpoints, even if built partly
from later years. Columns count dates. The last column gives the
largest support of any other adult female in the unit.

| Young caller | Mother | Type | Young dates by year | Mother | Best covered rival |
|---|---|---|---|---:|---:|
| Thumb | Fingers | 1+1+3 | none | 1 | 7 |
| Thumb | Fingers | 5R1 | none | 0 | 9 |
| Scar | Pinchy | 1+1+3 | 2005 × 6, 2008 × 1, 2010 × 2 | 3 | 4 |
| Scar | Pinchy | 5R1 | 2008 × 1, 2010 × 1 | 9 | 2 |
| Oedipus | Jocasta | 1+1+3 | 2007 × 1, 2008 × 3, 2009 × 1, 2010 × 1 | 1 | 1 |
| Oedipus | Jocasta | 5R1 | none | 4 | 2 |
| Spoon | Fork | 1+1+3 | 2009 × 1, 2010 × 1 | 0 | 2 |
| Spoon | Fork | 5R1 | 2009 × 1, 2010 × 2 | 0 | 3 |

Require two dates per endpoint year and per adult, with at least one
rival. Only one caller in one unit meets this rule against the planned
three in two units. Only four dates even have all three roles together
for the same type, all 1+1+3. Scar has 23 January and 3 February 2005
and 12 February 2010. Oedipus has 4 May 2008. None has two such dates
at both ends. Same date alone cannot establish contact.

## Scar's split fives

Divide four click gaps by their sum. Average within day then across
days equally per caller, separately for each young endpoint year.
Sum absolute differences across the four components (L1). Advantage
equals mean rival distance minus maternal distance. We expected it to
rise while maternal distance fell.

| Scar | Calls | Pinchy (3 dates) | Mysterio (4) | Puzzle Piece (2) | Advantage |
|---|---:|---:|---:|---:|---:|
| 2005 | 35 | .031046 | .098723 | .057666 | +.047148 |
| 2010 | 80 | .038858 | .149515 | .015586 | +.043693 |

Annual changes were +.001562 in maternal distance and −.000691 in
advantage. Rebuilding after each of 32 date deletions gives 25 with
both directions opposite prediction, two with only advantage rising,
and three with both predicted signs (omit 23 January, 3 February or
17 February 2005). The last omission removes an adult reference date
and gives −.008530 and +.009401 per year. Removing either 12 February
or 4 March 2010 loses the comparison. Deletions overlap and many
leave the data for Scar unchanged. A separate direct calculation
averaging each gap proportion over dates reproduced all six distances.

### Descriptive minimum of one date throughout

| Caller | Type | Years | Maternal distance change/year | Advantage change/year |
|---|---|---|---:|---:|
| Scar | 1+1+3 | 2005–10 | +.001562 | −.003164 |
| Scar | 5R1 | 2008–10 | +.002067 | −.000548 |
| Oedipus | 1+1+3 | 2007–10 | +.025757 | −.040750 |

Quasimodo joins the split-five rivals for Scar. Averaging types within
caller then callers equally gives +.013786 and −.021303. Across date
deletions the latter ranges from −.023279 to −.001856. Omitting either
6 February or 13 April 2010 loses Oedipus. Restrict Scar to 2005 and
Oedipus to 2007–08 per #27 and only Oedipus remains at this minimum
(+.041711, −.076766). These checks cannot establish divergence either.

## Replay and limits

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Dominica Sperm Whale Project observations, Project CETI revision
`7228c8eed2cc27ddd23b74c51aeccec9d762389e`. The script verifies
SHA-256 and prints all retained dates and caller counts.

```sh
python3 -I experiments/maternal_rhythm.py "$D/S01/DominicaCodas.csv"
```

Of 4,388 rows in 2005–10, 2,443 meet the type and gap conditions.
Remove four rows in repeated date/gap groups, 1,549 unknown and 55
unlabelled under #27. No unit mismatches. The remaining 835 calls in
81 caller/type/date cells comprise 481 adults and 354 young calls.
Caller IDs are catalogue assignments. Timing alone cannot verify
sources, echoes or overlapping encounters. There is no independent
split, inference about a listener, or evidence of learning here.
Pace, recording channel and changing social context remain possible
explanations. A decisive follow-up needs independently identified
families with repeated dates at both ages, mothers and the same rival
females recorded across both periods, and comparable duration and
recording conditions.
