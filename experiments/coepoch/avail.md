# The second catalogue can cover at most eight of 21 shared cases

[Plan](avail-plan.md) · [Code](avail.py) · [Group and panel counts](avail.csv)

**The planned majority cannot be checked on the available recordings.**
Eleven spent test cases in georges2022 and two in jordan2022 fall
outside the exported time spans of the corresponding devices.
Only eight cases in three groups have both recordings, and at most
six can pass the required track counts before any alignment.

| Panel and unit | Total | No device | Outside span | Covered | Track counts compatible |
|---|---:|---:|---:|---:|---:|
| Test links | 407 | 68 | 186 | 153 | 134 |
| Test shared cases | 21 | 0 | 13 | 8 | 6 |
| Test company pairs | 9 | 0 | 5 | 4 | 4 |
| Development links | 196 | 0 | 0 | 196 | 182 |
| Development shared cases | 29 | 0 | 0 | 29 | 29 |
| Development company pairs | 14 | 0 | 0 | 14 | 14 |

Each pair needs at least one qualifying control. Track counts mean
one or more company tracks for a link, two or more for a shared case
and exactly one lone track. The file rows require ≥1 track only.
Twelve of 22 distinct test case files and 209 of 452 test link files
were covered. No additional losses arose from missing stamps within a
device's deployment spans, ambiguous exact keys, fit below 70 or day
kind other. No covered units had missing or blank day classifications.
Spans are first to last exported recording per deployment. Missing
coverage is not a contrary measurement or evidence of silence.

**Deployment matters.** A device shared across catalogue deployments
appears in 200 test links, 17 test cases and every development link.
AMAR507 and AMAR504 occur in the catalogue on earlier deployments,
so their presence alone would give spurious coverage. Conversely
AMAR705 and AMAR511 also recur but the exact stamps resolve them.
No queried stamp matched several deployments. The lookup always
requires device and UTC stamp together.

## Shared methods

The original [pulse extraction](../who/pull.py) uses the zero-tilt
[far tracks](../adeon/far.py) and [length.cepstra](../adeon/length.py)
before [peak selection](../who/who.py). In [#2986](../../tools/whale-minutes.md),
[listen.py](../whale-minutes/listen.py#L145-L181) removes suspected
echoes and links three-dimensional directions while reusing lander
and far routines and thresholds. It [also calls length.cepstra](../whale-minutes/listen.py#L205-L211).
[The new pulse lookup](../whale-minutes/tables.py#L89-L96) requires
a click overlap fraction ≥0.7 with an internal extraction and uses
length.spacing. Thus shared sound and related processing limit the
independence of [the transfer](transfer-plan.md). Agreement cannot
establish animal identity.

## Replay

Credit UNH, JASCO and NOAA NCEI for [AEON](../../SOURCES.md#s-aeon-aeon-recordings)
and [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
@abarsegov for the track and pulse procedures, @SeiOkami for the
[#3130 audit](../recheck-company-identity/plan.md) and @lemonleks for
[the second release](https://github.com/DenisSergeevitch/whales2human/tree/a22abeee7232d81ccc30833fad54fabc93708b8d/experiments/whale-minutes).
With both pinned Git revisions available run
`python3 -IB experiments/coepoch/avail.py`. Only aggregates are written.
