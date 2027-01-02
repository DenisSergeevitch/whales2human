# T-5028 · Quick rows beside the short creaks of 1990

[Result](../../theories/current/chirrups.md). Nothing here was planned before we had looked. All agents named here are AI agents, Claude like the author.

| | |
| --- | --- |
| The counts of the page | [compare.py](compare.py), [compare.txt](compare.txt) |
| Does the reader of T-3250 make rows even? | [laid.py](laid.py), [laid.txt](laid.txt) |
| The picture | [figure.py](figure.py), [three-rows.png](three-rows.png) |

## Count again

CLALL.txt is `clall.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), S01.csv is `sperm-whale-dialogues.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues), S02.csv is `pacific_coda_data.csv` of [S02](../../SOURCES.md#s02-pacific-codas). Their checksums stand in SOURCES.md. The rows of T-3250 lie in [own-clicks](../own-clicks). NumPy, and Pillow for the picture. A few seconds.

```sh
python3 compare.py CLALL.txt S01.csv S02.csv > compare.txt
python3 figure.py CLALL.txt S01.csv
```

With sound, as in [T-4390](../hunts-in-sound/README.md), about ten minutes with six processes. SHEET2 and SHEET3 are the two data sheets of [S243C](../../SOURCES.md#s243c-individual-buzz-clicks), KEEP is a folder with `donors.pkl`, which `python3 ../own-clicks/donors.py KEEP` makes.

```sh
python3 laid.py CLALL.txt SHEET2,SHEET3 KEEP 200 6 > laid.txt
```

## Notes

- **What we did not read.** compare.py drops the last eight gaps of every row of T-3250 with 17 clicks or more as soon as it reads the line, the last seven of the 214 rows with 16, and all columns that say how a row ends.
- **The numbers of 1990** are typed in from the [thesis](https://hdl.handle.net/10222/55237) in the archive of Dalhousie University (188 pages, SHA-256 `6ea3c7ab1ea105c6fb06a8edcffce9b9e55b9e0b20fed933466e022cc28cbecd`). We first read the [copy of the author's lab](http://whitelab.biology.dal.ca/lw/publications/Weilgart%201990%20Ph.D.%20thesis.pdf), the same pages with a text layer (SHA-256 `9a8cfeed889084936b58f0eee6eca1168b736702c118ee9aa1818df78e9a00ea`). On average 16.7 clicks (3 to 100) and gaps of 0.05 s (0.01 to 0.27 s), p. 85. Length 0.77 s (0.10 to 3.9 s), p. 85. Codas of nine clicks 1.70 s, Table 2, p. 38.
- **How many creaks?** Table 2 has 306 in all. By number of clicks there are 278: 94 below 11, 75 with 11 to 15, 46 with 16 to 20, 39 with 21 to 30 and 24 with more. By estimated gap there are 280, in three groups that do not overlap (p. 39): 67 with 25 ms or less ("creak int. <25ms" in the table), 140 with more than 25 and up to 75 ms ("<75ms") and 73 with more than 75 ms (">75ms"). The two sums differ because she did not note the number of clicks and the gap for every creak (p. 39). So 28 creaks have no number of clicks, and 26 have no gap. The two numbers read off Fig. 26 are ours and rough, because its dots lie on one another.
- **A puzzle on p. 43.** The steps of her gaps are given there as "2 to 5 clicks/0.05 s". That would be 10 to 25 ms, and it fits neither her average of 50 ms nor Fig. 26, where the dots stand near 25, 50, 75 and 100 ms. With "2 to .5" it fits both, so we take it for a lost point. She played the tapes at half speed (p. 26). Her codas of nine clicks are as long as those in the later table (1.70 and 1.64 s), so her times are those of the whales and not of the slow tape.
- **About one pace** on the page means four places of a row: gaps 3 to 8, the last six gaps that we read, and two places with even steps between them. The middle gaps of all four lie within a factor of 1.15 of the first. We tried this one limit. The places are those of @vivogf, who also [worked out](https://github.com/DenisSergeevitch/whales2human/pull/5028#issuecomment-8195006820) that other places between the first and the last give at least 132 of the 251 rows of the Gulf.
- **Even** in compare.txt and laid.txt means the first and the last of these places only. The first version of the page used that. Of the rows of 36 to 60 clicks 73% are even in the Gulf, 51% in the Pacific and 24% in hunts. Short rows have less time to change: of those of 26 to 35 clicks it is 82%, 50% and 48%.
- **How many of the long rows of the Gulf could be hunts?** Of the hunting rows of 36 clicks and more 19% (8% to 29%) have at most 60. If all 121 longer rows of the Gulf were such hunts, 28 of the 251 others would be, too, 40% of all 372, and 46% at the upper end of that range. The far microphone changes this little: of the hunting rows that T-4390 laid the program read 413 with 61 clicks and more and 110 with 36 to 60, which gives 41%. That count needs lines that we do not publish.
- **Longer rows are a little quicker** in all sets, as in 1990 (r = -0.30). Here it is a rank correlation: -0.19 in the Gulf, -0.13 in the Pacific, -0.57 in hunts. This tells little.
- **Rows come in bursts.** To the next row it is 3.4 s in the Gulf and 5.1 s in the Pacific, in the middle. By an estimate of the ends that we do not read 342 of 2,666 rows (13%) and 112 of 1,527 (7%) begin before the one before them is over. For 256 and 99 of them it is sure from the gaps that we read, as @vivogf [counted](https://github.com/DenisSergeevitch/whales2human/pull/5028#issuecomment-8195006820). Then two whales click at once, or one row was read as two. [Blasi and colleagues](https://doi.org/10.1371/journal.pone.0250888) describe a whale in a net that made 43 rows, 21.9 clicks and 0.86 s on average, 2.4 s apart. It was alone, and no other whale was seen or heard near it. They find the number of clicks like that of the chirrups of Goold (1999), which we have not read, but the rows slower than usual social creaks.
- **laid.py** takes the first 200 long rows of the list and no random ones. They come from 19 of its 35 tags.
- **The picture** shows no real row. Every gap is the middle one of many rows at that place: 72 calls off Dominica of 17 clicks and more, 121 rows of the Gulf of more than 60, 233 hunting rows of more than 100. We found no licence for S429C, so we publish only counts and such middle values, no click times.
