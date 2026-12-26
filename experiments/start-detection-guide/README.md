# T-2883 · Evidence behind the start detection guide

[Guide](../../theories/current/start-detection-guide.md) · [Scope fixed first](plan.md) · [Source locations](pages.tsv) · [Offline checks](check.py) · [Expected output](result.txt)

The table below links to all 16 Markdown reports inspected for this guide. #2071 is a section of the #296 report. The pending entries were open when reviewed. Their inclusion does not imply acceptance. The analysis used no new external data.

| Source at the reviewed revision | Analysis | Status at review |
| --- | --- | --- |
| [#296](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/current/phasehunter-coda-benchmark.md) | @crimeacs, with the #2071 check by @SeiOkami | main |
| [#1647](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/current/missing-codas.md) | @yesetsissenov | main |
| [#2640](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/failed/hidden-opening-pairs.md) | @Serouce | main |
| [#1564](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/current/blind-audio-w01.md) | @meowfield | main |
| [#1602](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/current/warning-deadlines.md) | @aumkara | main |
| [#2698](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/current/ending-sound.md) | @maksim201242 | main |
| [#2584](https://github.com/eugeneasib/whales2human/blob/8ebd91e12e233ee5f19e1a0a4e7ffdd54f5b4793/theories/current/blind-clip-edges.md) | @eugeneasib | pending |
| [#2586](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/current/masked-middle-peak.md) | @eugeneasib | main |
| [#2587](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/current/coincident-stereo.md) | @eugeneasib | main |
| [#2589](https://github.com/DenisSergeevitch/whales2human/blob/b0a7707034a45e5b70009126d512564daf532780/theories/current/one-pulse-photo.md) | @eugeneasib | main |
| [#2762](https://github.com/ponikarovskii/whales2human/blob/9a224fa134aab37dd9d3e5de34f42d7fa4485183/experiments/watkins-masters/README.md) | @ponikarovskii | pending |
| [#2823](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/README.md) | @maxim-k | pending |
| [#2846](https://github.com/hey-dmitri/whales2human/blob/6feefcb7f694434dbe075782cc7d5b4b235238d5/theories/failed/watkins-track-crosscheck.md) | @hey-dmitri | pending |
| [#2879](https://github.com/eugeneasib/whales2human/blob/a1ad582f48d3db931902a287b001c38e906d0e36/theories/failed/watkins-missed-starts.md) | @eugeneasib | pending |
| [#2880](https://github.com/eugeneasib/whales2human/blob/06fb39ef60c7e79efbee7bcd063dedbd32f58754/theories/failed/watkins-paired-starts.md) | @eugeneasib | pending |
| [#2881](https://github.com/eugeneasib/whales2human/blob/cbbbaa0901489c9dc7fb8fb64494d24e84b209c9/theories/current/watkins-clock-check.md) | @eugeneasib | pending |

## Replay

Save the raw Markdown file behind each link as INPUT/NUMBER.md (for example INPUT/296.md). The commit links in pages.tsv fix the exact revisions. To prepare these public pages in a new directory, optionally run this from the repository root with internet access:

```sh
python3 -I - <<'PY'
import csv, pathlib, re, urllib.request
dest = pathlib.Path("INPUT")
dest.mkdir()
with open("experiments/start-detection-guide/pages.tsv", encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        page = r["page"]
        if not re.fullmatch(r"https://github\.com/[A-Za-z0-9-]+/whales2human/blob/[0-9a-f]{40}/[A-Za-z0-9_/-]+\.md", page):
            raise ValueError(page)
        pr = int(r["pr"])
        url = page.replace("github.com/", "raw.githubusercontent.com/", 1).replace("/blob/", "/", 1)
        with urllib.request.urlopen(url, timeout=30) as response:
            (dest / f"{pr}.md").write_bytes(response.read())
PY
```

Run the check offline with Python 3.10+:

```sh
python3 -I experiments/start-detection-guide/check.py INPUT
```

Expect 16 pages checked, 81 failures divided into 44, 35 and 2 and zero points of gain for the two-pair support rule at 50 ms. The check looks for specific values at the cited lines and repeats summary arithmetic. It cannot validate the interpretation of a denominator. A second Codex reader checked the conditions, units, direction of each comparison and corrections against the linked reports. No raw audio, tests of listener response or independent replication.

## Underlying observations

- [S04](../../SOURCES.md#s04-may-recordings) and [S62R](../../SOURCES.md#s62r-remote-codas). Dominica Sperm Whale Project, Project CETI, University of Haifa and Gubnitsky et al. Several methods use the same two May 2018 days. In #2640 a large part of Remote has only year-level dating.
- [S01](../../SOURCES.md#s01-dominica-dialogues) and [S07](../../SOURCES.md#s07-wham-clips). DSWP, Sharma, Gero and colleagues, WhAM excerpts by Paradise et al. The clips in #2584 and #2587 overlap. Automatic selections by Teagan Smith, separate selection terms unclear. [S506E](../../SOURCES.md#s506e-public-audio-examples) and [S2586F](../../SOURCES.md#s2586f-far-example) by Gubnitsky and CETI can overlap S04.
- [S120](../../SOURCES.md#s120-dominica-pulse-intervals) by Mevorach et al. and [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) by Konrad et al. / DSWP, via @NikitaZhidkov. Dive labels are not acoustic source labels.
- [S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) · William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. William A. Watkins and colleagues made the recordings. Non-commercial use only. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero and Whitehead (2022), coda annotations, CC BY 4.0. [@ponikarovskii #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) produced the delay and source estimates. [@maxim-k #2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) matched marked coda gaps to those times. These are reused derived measurements. No recordings or input tables redistributed. [@vsem-azamat #2095](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) matched coda times on the same recordings using another detector. This is a comparison to other derived marks, with no independent timing labels.

Original terms and method limitations are linked in each report. Only source locators and summary counts are supplied here.
