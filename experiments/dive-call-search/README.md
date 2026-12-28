# T-2847 Search for diving calls

[Result](../../theories/failed/dive-call-search.md) · [Plan](plan.md) · [#2847](https://github.com/DenisSergeevitch/whales2human/pull/2847) · @crimeacs with Claude Code

```sh
cd experiments/dive-call-search
python3 -I check.py    # Python only, a second; prints check.txt
```

| File | What it holds |
| --- | --- |
| `sea.csv` | For each place and similarity: moments won by a diving call and by its decoy |
| `dominica.csv` | Dominica by source, similarity and six random draws of decoys, with the wins that start within 50 ms of an expert-marked call. Draw 0 is the draw of the full scan |
| `days.csv` | The same for the Gulf at .55 or more, by day |
| `dolphins.csv` | The same for the dolphin recordings, by campaign, date and species. The first version took the campaign number `102006` for a day |
| `settings.csv` | 68 settings on the first half: share of marked calls found at 10 false matches per 100 h, with and without calls that the patterns came from |
| `halves.csv` | Both halves of the marked calls: found by three settings at 1, 7 and 10 false per 100 h, by source, without calls that the patterns came from |
| `final.csv` | Last test: marked calls found in each recording, at 7 false per 100 h |
| `judged-dominica.csv` | Detector first, then the picture: 165 Dominica calls with a known direction, the chance with expert and with detector click times |
| `judged-days.csv` | The same at sea: calls found and said to be diving, by place and day. [Plan](plan-judge.md) |
| `segmenter-calls.csv` | A network with two answers, sperm whale and dolphin: its answers for each detected call off Dominica and Madeira. [Plan and result](plan-segmenter.md). Programs: `segmenter.py`, `segmenter_final.py`, `segmenter_ping.py`. Every row names its recording and the place of the call among the listed calls of that recording, in order of time. Madeira (CC BY 4.0) also has the start of the first click in seconds from the start of the original WAV. Dominica has no start times: the source folders state no licence, and these rows were chosen by matching the expert marks, so the times would nearly copy them |
| `segmenter-california.csv` | The same network on 364 clips of 8 s of DCLDE 2015, one row per clip: file, start, label, both answers, the pitch rule and the two controls. [Plan and result](plan-segmenter-california.md). Program: `segmenter_california.py` |
| `tags.txt` | What the four tag programs print |
| `reef-files.txt` | The 100 Gray's Reef files, our stand-in for "no sperm whales" |
| `programs/` | What we ran. They need the recordings and our folder layout, so they document the method and do not run from here. The tag tests also need S19A and S06. No sound, labels or patterns are included. |

`dom_split.py` made `dominica.csv` after the second review. `review_tables.py` made `dolphins.csv` and `halves.csv` from the saved scores. Order of the others: `tagtest.py`, `tagtest2.py`, `tagtest3.py`, `tags2018.py` (tags) · `seascan.py`, `seareadd.py`, `seadiag.py` (all recordings) · `soundtest.py` (settings) · `final.py` once, then `compare.py` (last test) · `judge.py` (detector first, Dominica), `gulf_find.py`, `gulf_judge.py` (at sea).

## Selection of the tag calls

From the 3,933 calls of S19A, one step after the other:

| Kept | Calls | Whales |
| --- | ---: | ---: |
| Marked as the wearer's own | 1,423 | |
| Not claimed by two tags | 1,313 | |
| Movement of S06 readable | 1,288 | |
| Listed with spectra in S2B, same length within 1 ms | 1,236 | 15 |
| One spectrum for every click, 3 or more clicks | 1,224 | 15 |
| Whale named in `codamd.csv` | 1,156 | 13 |

The review counts 1,264 calls and 15 whales. We get 15 as well before the last step, which drops 68 calls of the two whales without a name there. We did not find the exact rule that gives 1,264.

## Where each set comes from

| Set in `sea.csv` | Hours | Source |
| --- | ---: | --- |
| gulf | 1,376 | [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) |
| gulf judged | 40 | SRHGOM: the 40 whole hours of [T-1765](../../theories/current/gulf-codas.md), picked there as the most promising, so not typical |
| reef | 419 | [SANCTGR](../../SOURCES.md#sanctgr-sanctsound-at-grays-reef) |
| dolphins | 32 | [SDCLDE11](../../SOURCES.md#sdclde11-dolphins-of-the-2011-workshop) |
| dominica, by source | 2.8 | May 2018 tags: [S04](../../SOURCES.md#s04-may-recordings). Clips: [S07](../../SOURCES.md#s07-wham-clips). CETI remote: [S62R](../../SOURCES.md#s62r-remote-codas), only cuts of 19 to 38 s from the 33 recordings, 0.31 of 1.03 h |
| hawaii, hawaii pilot | 0.8 | [S08](../../SOURCES.md#s08-hawaiian-array) |
| dev | 6.7 | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) |
| sanct | 8.6 | One-minute pieces with and without marked sonar from other stations of SanctSound (Channel Islands, Olympic Coast, Monterey Bay, Hawaii, Papahānaumokuākea), NOAA and U.S. Navy, [doi:10.25921/saca-sp25](https://doi.org/10.25921/saca-sp25) |
| train | 11.3 | Training sound of our click detector, 503 pieces: 152 from S08, 120 from SADEON, 86 from SanctSound (sonar, snapping shrimp), 136 of killer whales from Palmer and Joy, DCLDE 2027 ([doi:10.25921/15ey-mh50](https://doi.org/10.25921/15ey-mh50)), 9 of dolphins from [SDCLDE15](../../SOURCES.md#sdclde15-dclde-2015-california-harps) |

## The earlier rhythm search

`scan.py` and `read.py` looked for the 180 quick fives by click times alone (each gap within 8 ms, quiet before and after). In 1,376 h of the Gulf it gave 47 matches, and 26 to 31 for uneven rhythms of the same length. At Gray's Reef it gave 30, against 15 to 30. The two clear Gulf calls were already known to us. No sea passed its controls.
