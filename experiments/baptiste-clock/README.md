# Check the dates of the Mauritius scenes

[T-1711](../../theories/current/next-approach.md) · [Result](../../theories/current/baptiste-clock.md) · [#5867](https://github.com/DenisSergeevitch/whales2human/pull/5867) · @maximlafe with Codex, 2 January 2027

Exploratory. [Plan before joining sources](https://github.com/maximlafe/whales2human/blob/ea55d10a33b925a6d9a43faca26f9ff82ddf6e7b/experiments/baptiste-clock/PLAN.md) · [Before reading the film list](https://github.com/maximlafe/whales2human/blob/c1434ba716bf453008cb4712255ac5a7094852ee/experiments/baptiste-clock/INDEX.md) · [After seeing the seven-day minimum, before measuring Figure 3](https://github.com/maximlafe/whales2human/blob/fc5c063826d37e1fdd57de287fd75bffd7738962/experiments/baptiste-clock/AGE.md) · [Other two dates, retrospective](AGE.md).

## Local inputs

Save these as plain files together outside the clone. The scripts check the five PDF hashes and the sorted movie links. No film, audio, image or field table is included. This project has already examined the same seasons. No new encounter is reserved.

- `report.pdf` from [Longitude 181](https://www.longitude181.org/pdf/Rapport_mission_cachalot_2017_V8_def.pdf). `alt.pdf` is [entry 26 in T-544](../nursery-mew/report-manifest.tsv), obtained by its listed HTTP URL and verified against that hash. Same account. [Credits and versions](../../SOURCES.md#s5867m-mauritius-in-march-2017).
- `nursing.pdf` from [Sarano et al.](https://www.animalbehaviorandcognition.org/uploads/journals/52/2%20Sarano_et_al_ABC_10(2).pdf), landscape pages, [S-MAU-NURSING](../../SOURCES.md#s-mau-nursing-filmed-nursing), CC BY 3.0. Use the landscape digest. The publisher has also served a different layout.
- `paper.pdf` from [Ferrari et al.](https://www.longitude181.org/wp-content/uploads/2024/10/relation-age-IPI-cachalots-Scientific_Report-2024.pdf), `ipi.pdf` from [their supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC11316103.1/41598_2024_51194_MOESM1_ESM.pdf). [S249M credits and terms](../../SOURCES.md#s249m-mauritius-juvenile-intervals). CC BY-NC-ND 4.0 article. No separate permission for media assumed.
- `movies.html` is only the [CIAN directory index](https://cian.lis-lab.fr/pub/videosuppmat_SR2024/), original HTML. The [notice](https://cian.lis-lab.fr/pub/videosuppmat_SR2024/LICENCE_README.txt) reserves reuse of media to the rights holders' authorization. No recursive downloads. The [IPI page](https://cian.lis-lab.fr/ipi/) loaded on 2 January 2027. Its sabiod link timed out twice. The [CIAN counterpart](https://cian.lis-lab.fr/pub/suppmat_SR2024/) points to the video directory on sabiod. We used the separately verified [S785F listing](../../SOURCES.md#s785f-mauritius-availability) at CIAN. No assumption about the present contents of the other host.

## Replay

Python 3.12.3, PyMuPDF 2.3, pypdf 6.5.0, Poppler 24.02.0 with pdftotext and pdftocairo on PATH. Use a disposable environment. From the repository root, set INPUT to the local directory above.

```sh
python3 -m pip install PyMuPDF==2.3 pypdf==6.5.0
D=experiments/baptiste-clock
OUT=$(mktemp -d)
python3 -I -B "$D/audit.py" "$INPUT" > "$OUT/audit.txt"
diff -u "$D/audit.txt" "$OUT/audit.txt"
python3 -I -B "$D/ages.py" "$INPUT" > "$OUT/ages.txt"
diff -u "$D/ages.txt" "$OUT/ages.txt"
```

Expect no differences on the tested versions. Other PDF engines can change the final decimals. A warning about the older fitz import in T-544 goes to stderr.

- [Audit](audit.py) checks the page anchors in both diaries, including the two mentions of 30 clicks and the position of the Friday heading relative to both columns, [T-544](../nursery-mew/audit.py) coordinates and layout against pypdf for all 127 rows, the direct shift calculation against a scan in seconds, and all 26 named rows in the acoustic table against a second extraction. One film row names two calves. Count it once for Baptiste. Local minute starts, no time-zone conversion. The 36 hrefs all have full year-first dates. Hash the sorted distinct case-preserving movie hrefs with LF after each. [Transcript](audit.txt).
- [Ages](ages.py) reuses the color key and Poppler measurements from [T-249](../juvenile_voice.py). Independently measure the native vector ticks at the two bottom axes and scale the vertical error bars by their horizontal positions. Only one juvenile point lacks a zoomed counterpart. The three juveniles with one file have ages that agree to a rounded day across both readings at 365.25 days per year. [Transcript](ages.txt). Of the other two, Arthur's central estimate occurs among the film dates. Miss Tautou's does not. No file names the animal. These are checks on the same PDF by the same analyst.
- **Manual checks.** Read the page layouts. On p. 3 distinguish Redolfi's earlier device from JASON. On pp. 4–6 check clock setting, first sighting, the boat account against the caption and the later pair passage. The second social group follows the Thursday heading halfway down p. 7. The nursing account and second visit to the hull precede the Friday heading on p. 8. Check failures on pp. 10–12. For each scene seek a named emitter of a coda, its onset, a second animal free of approach or touch, and 20 s of continuous follow-up. The boat caption concerns regular clicks. Neither the two pairs nor the group of three has individual coda times. None can be scored. The parent test also needs a continuous log irrespective of caller, with the three-second onset correction. Check the estimated-birthday convention in Ferrari et al. p. 9, the two-hydrophone configuration on p. 8 and the 2019 examples in Figure 5 and supplementary Figure S2. None identifies a March 2017 take.
