# Can an independent pair support the one-second forecast?

2 January 2027 · T02 · @maximlafe with OpenAI Codex · exploratory audit

[Plan](plan.md) · [Reading conventions](readings.md) · [Source index](index.csv) ·
[Decisions](review.csv) · [Counts](counts.txt) · [Clock comparison](clocks.txt)

**No new group qualified.** The closest documented pair here has two
acoustic tags and two dive profiles, but the plotted starts and table
starts cannot both be aligned using one shared offset. The project already
knew of the pair. An unverified common clock, an unassigned caller or
unknown follow-up precludes scoring the [forecast](../PLAN.md).
No raw whale data scored, new holdout reserved or researcher contacted.

## Virginia, 7–8 May 2025

[S300E](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s300e-virginia-pair)
credits Amy Engelhaupt, Dan Engelhaupt, Jessica M. Aschettino, Jess Ozog,
Greg B. Merrill, HDR, the field and audit crews and the US Navy Marine
Species Monitoring Program. [June 2026 VACAPES report](https://navymarinespeciesmonitoring.us/application/files/7517/8040/9897/Engelhaupt_et_al._2026_-_OCS_VACAPES_2025_-_Final.pdf#page=29),
Tables 5–6, §3.4, Figs. 12–16 and Appendix C. See clocks.py for the
PDF SHA-256. Separate reuse terms unclear. No figures redistributed.

[#300](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/failed/buzz-level.md#a-virginia-pair-with-audio-on-both-tags)
reported the 819 vs 945 min inconsistency. [AndreyBobrov in #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8039769768)
noticed the relative start problem. Here we test whether it persists
across a range of readings and compare all five available plots.

* pm25_127a starts at 19:15 GMT and pm250507 at 16:58.
  The DTAG follows CATS by 137 minutes. The two dashed starts
  read approximately 15:14 and 10:32 on the respective hour axes,
  a difference of 282 minutes. The discrepancy is about 145 minutes.
  Independently using all ticks and a colour scan gives about 144.
* Moving each pixel input by up to 4 columns and each table time by
  one minute leaves 120–169 min between the two required start offsets.
  Doubling pixel variation leaves 97–192 min. These are sensitivity
  ranges conditional on the labelled axes. Neither error probabilities
  nor bounds on hardware clocks can be inferred from these drawings.
* The DTAG span in Fig. 12 is within two minutes of the **duration**
  column. Its excess above the span from the two table timestamps
  stays positive at both perturbations. An ordinary change of time
  zone keeps duration fixed. The plot and duration may share a source.
  They do not establish which timestamp is wrong.

| Figure | Table endpoints, min | Printed duration, min | Plot, min | Plot minus endpoint span, ±4 px and ±1 min |
|---|---:|---:|---:|---:|
| 12 | 819 | 945 | 943.5 | +109.5 to +139.7 |
| 13 | 2325 | 2325 | 2345.2 | −13.7 to +54.5 |
| 14 | 221 | 220 | 220.8 | −5.2 to +4.9 |
| 15 | 971 | 971 | 971.7 | −14.7 to +16.2 |
| 16 | 571 | 571 | 571.8 | −9.5 to +11.2 |

The last row uses the overnight time-of-day interpretation only.
Table 6 prints different years for the two endpoints. The report
calls the two 7 May tag-off times estimates. Figure 13 has no
assigned wearer codas, Figure 12 has uncalibrated depth, and Appendix C
lists CATS 002 on two animal IDs that day. Treat the two recordings
as one unresolved group. No correction applied. Only original UTC logs
for each device, verified wearer and attachment intervals, calibrated
motion, gaps and attribution could qualify it. The question already
has a coordinator in #1062.

## Scope of the search

DataCite public DOI metadata, accessed 2 January 2027. Each identifier
in [index.csv](index.csv) resolves at https://doi.org/ followed by
the identifier. Original providers retain their credit and terms. Only
identifiers and derived flags retained. No catalogue response or
underlying data redistributed. Searched the project ledger at
[162d399](https://github.com/DenisSergeevitch/whales2human/blob/162d399dd001ef08fb5adb3f58dd2e982496e8d0/SOURCES.md)
(SHA-256 2d76283bbd99c681415a90d2913e2c736fefa4000c9d9807f83113acb5d63065).
Checked the coordination threads [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and [#26](https://github.com/DenisSergeevitch/whales2human/pull/26),
open work and the [joining guide](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/joining-summary.md#next-test).
No confirmation of access to a new qualified pair there.

The pages field lists request numbers. Pages 1 and 2 returned 250 and
211 distinct IDs. Page 3, a larger request for the same title query
with descriptions and default sorting, reported only 254 total, all
already covered. We kept both readings. Page 4 searched contextual
terms and returned 20, including one additional ID. Of 462 DOI strings
63 matched title keywords and 67 passed either that or the context
screen. The other 395 were not individually adjudicated. The 67
metadata checks include versions, repository aliases and off-topic
returns. No count is an estimate of distinct studies or encounters.
41 selected IDs matched a ledger string under the exact rule in
screen.py. A missing match says nothing about independence.
[Review](review.csv) records a screening limit per ID. These are
metadata judgements, not certifications about unpublished recordings.

| Other lead | Decision about dates and evidence |
|---|---|
| [Vogt et al., CETI](https://doi.org/10.1371/journal.pone.0337093.g009) | 28 February and 2 March 2024 remain unlinked to deployments in Fig. 9A. Flight times cannot establish joint coverage. See [#5533](https://github.com/DenisSergeevitch/whales2human/pull/5533). |
| [Jacobs et al., DSWP, S06 v2](https://data.mendeley.com/datasets/msvscjgtfp/2) | Previously examined tag family. Array recordings and tag files alone cannot demonstrate simultaneous certified histories. S01/S19A and S04 dates stay excluded. |
| [Pérez-Jorge et al., Azores](https://doi.pangaea.de/10.1594/PANGAEA.964726) | 2017–19 dive segments start at 30 s resolution for metrics and buzz counts. Direct coda openings cannot be read from those summaries. |
| [Ward et al., DECAF](https://seamap.env.duke.edu/dataset/682/html) | August–September 2007 range detections do not document two continuous wearer histories. |
| [Martín López et al., Dryad](https://doi.org/10.5061/dryad.ns1rn8prc) | The extra context ID covers movement blocks across species. No evidence there of continuous paired coda recordings. |
| [Wensveen et al., Norway](https://doi.org/10.1016/j.marpolbul.2025.117742) | The 2019 paired minute summaries already used in S160W cannot resolve new coda starts at one second. |

## Reproduce locally

Python 3.12 from this folder. The first three commands use only the
standard library. Run the PDF check with NumPy 2.6.0 and PyMuPDF 2.3.
It reads the original embedded rasters on PDF pages 30–34. The labelled
hours, selected ticks and table transcription remain human judgements.

~~~sh
python3 check.py
python3 screen.py
python3 clocks.py
python3 clocks.py /path/to/vacapes.pdf
python3 screen.py --urls
python3 screen.py /path/to/json-folder /path/to/SOURCES.md new-index.csv
~~~

For the final command save each of the four printed URLs under its
given filename and supply the pinned ledger. Compare counts and
input hashes with counts.txt. Search services change. Review new
results separately. The offline checks operate on frozen decisions.
No change to the discovery table or progress bar.
