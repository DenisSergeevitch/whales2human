# T-1230 · Could we rerun the forecast on independent recordings?

22 December 2026 · @storozhukkk with OpenAI Codex · [#1230](https://github.com/DenisSergeevitch/whales2human/pull/1230)
· [Frozen forecast](plan.md) · [Screening decision](decisions.md#independent-recordings-follow-up--22-december-2026)

**No eligible new pair found.** Some teams recorded nearby whales
simultaneously. I could not obtain a synchronized pair with the
measurements needed to score the prediction. No new minutes were
scored, so the [Norwegian result](../../theories/current/buzz-history.md)
remains inconclusive. The hypothesis still needs an independent test.

A useful release would place two distinct wearers on a common clock,
document their proximity, and give each whale's depth at minute start,
stroke count and whether a feeding buzz **started** in each minute,
including coverage and baseline flags. Raw records that support those
measurements would also work. Both histories must be complete for five
minutes. A's last minute must end at least 30 s before B's target
minute. Unknown activity cannot be coded as zero.

## The strongest leads

**Gulf of Mexico, 11 September 2002.** [Johnson, Miller and Tyack](../../SOURCES.md#s344j-simultaneous-tags)
report three tagged whales together for more than 11 hours. The other
whales' clicks reached the tags. Preliminary ranges were a few hundred
metres at the bottom of dives. The [SWSS team](../../SOURCES.md#s174g-gulf-trio)
described archived audio and motion files at Woods Hole in 2003
(§4.3.4). Present access is unverified. The [range plots](../../theories/failed/measured-companion.md)
likely describe this same encounter. Neither those plots nor the
published depth and creak symbols supply per-minute strokes, verified
start coverage or clock corrections for individual buzzes.

The best next target is the original **sw02_254a/b/c** recordings,
attachment and exposure logs and acoustic audit. Synchronize with
independent common arrivals, estimate clock drift and travel time,
and exclude disturbed or ambiguous periods before scoring. Keep the
trio together as one encounter. Its three pairings cannot supply three
independent tests.

**Gulf of Mexico, 27 August 2002.** The team's other simultaneous
deployment has a separate limit. [SWSS Table 3.2.2](https://espis.boem.gov/final%20reports/3041.pdf#page=44)
reports 0.89 hours on animal for 239b. Even granting **54 complete
bins**, at most 49 can be B targets after five earlier bins. As A, at
most 50 bins can end a five-bin history. Each can feed at most one
target on the other regular 60 s grid at a fixed offset. That is
**at most 99** forecasts across both directions before exclusions.
The frozen minimum is 100 per pair. The shorter duration in the
[click inventory](../../SOURCES.md#s300t-time-and-depth-at-clicks)
measures something different. This bound uses time on the whale.

**Alaska, July 2007.** [Mathias and the SEASWAP field teams](../../SOURCES.md#s1230a-alaska-tag-overlaps)
reported seven attachments on two dates in §§III.10.1.b–h.
Intersecting those reported intervals gives the following candidates.

| July date | Whale identifiers | Nominal shared minutes |
| --- | --- | ---: |
| 18 | 97 and 33 | 180 |
| 20 | 26 (first) and 97 | 115 |
| 20 | 26 (first) and 47 | 65 |
| 20 | 97 and 47 | 65 |
| 20 | 47 and 08 | 270 |
| 20 | 47 and 26 (second) | 266 |
| 20–21 | 08 and 26 (second) | 1,126 |

The last overlap runs from 15:04 to 09:50 the next morning. It does
not imply 1,126 minutes together. The July 20 account places whales
near the fishing vessel during hauling, then describes 26 leaving.
Whale 97 appears on both dates. The probes recorded sound at 4,096 Hz
and depth and acceleration at 1 Hz. I found dive plots and creak
rates, no aligned wearer streams with minute starts and strokes.
The synchronization procedure in chapter V concerns two array
recorders. It cannot calibrate these two wearable clocks.

## Checks against public releases

* **Norway.** Checked all 26,165 [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  and 17,710 [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  minutes before applying masks. Every tag's grid was continuous.
  Of 28 and 17 deployments, respectively, five and eleven unordered
  pairs overlapped. All five earlier and four later pairs were used.
  [248 and 250](../../theories/failed/two-tags.md) are double tags on
  single whales. The other five combinations add 254a or 255d on
  12 September 2019, already scored with 255b/c. This confirms the
  [previous inventory](../../theories/failed/norway-pair-separation.md).
  These are clock spans, including off-mask time. The team reported
  a depth sensor failure on 255d.
* **Multi-site click catalogue.** In [Marques's inventory](../../SOURCES.md#s300t-time-and-depth-at-clicks),
  118 labels gave 22 region, year and day-code groups with multiple
  labels. This is a way to find leads. It misses possible overnight
  overlaps and does not establish simultaneity. The [Kaikōura pair](../../theories/current/paired-records.md#two-instruments-on-different-animals)
  has about 363 minutes of nominal overlap. The click product gives
  elapsed time, tag and depth at detections. It lacks the required
  stroke and audited buzz coverage.
* **Dominica.** Eight of nine multi-label Dominica groups had at least
  two exact sensor names in [Jacobs et al. v2](../../SOURCES.md#s06-depth-and-posture).
  The 27 sensor files cover 2014–16. All 30 array WAVs are from
  13 April 2018. In a separate [adult and calf comparison](../../theories/failed/buzz-level.md#may-12--two-wearers-uncertain-reception)
  on 12 May 2016, nine coda matches constrain timing but cannot
  supply both feeding histories. The [2023 birth](../../SOURCES.md#s05-birth-encounter)
  has synchronized video and coda annotations, no paired feeding log.
* **DSWP and CETI.** [Zaffina et al.](../../SOURCES.md#s600z-dominica-movement)
  release 3,686 event rows across 34 deployment IDs and 336 across
  13 CETI unit IDs. Their [data policy](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/DATA_POLICY.md)
  explains the relative times and omitted raw streams. The event tables
  lack common clock anchors and continuous strokes. I did not infer a
  crosswalk to the earlier tags or treat missing events as negatives.
* **Other leads.** [Virginia 2025](../../SOURCES.md#s300e-virginia-pair)
  lacks paired minute stroke records and one depth calibration.
  The [Azores releases](../../SOURCES.md#s-pair-records-deployment-inventories)
  give segment or dive summaries. [Nemuro Strait](../../SOURCES.md#s1230j-nemuro-tag-schedule)
  has three Acousonde records on separate dates. None spans the
  intervening days. The [Burslem minute dataset](../../SOURCES.md#looking-beyond-dataset-titles)
  was listed as embargoed until 11 November 2027. Its contents and
  independence remain unverified.

## Repeat the checks

Start with the [original environment and two files](../README.md#t-1230-running-feeding-history).
Keep `P` and `D` from that setup. Run the following in a POSIX shell
at the repository root.

```sh
set -eu
I=$(mktemp -d)
M=https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/f35af43d1978877a95bf832dc5c2b2725512b377
Z=https://raw.githubusercontent.com/nplresearch/sperm-whale-foraging-tactics/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data
curl -fsSL "$M/ListOfTagsUsed.txt" -o "$I/inventory.txt"
curl -fsSL 'https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2' -o "$I/s06.json"
curl -fsSL "$Z/manifest.csv" -o "$I/manifest.csv"
curl -fsSL "$Z/dswp/buzz_events.csv" -o "$I/buzz_events.csv"
curl -fsSL "$Z/ceti2024/buzz_features.csv" -o "$I/buzz_features.csv"
"$P" -I experiments/buzz-history/availability.py "$D" "$I"
```

The [script](availability.py) verifies release hashes and the sorted
S06 names and provider hashes. It checks tag ranges and inventory
counts above, prints field names and recomputes the Alaska intervals
and Gulf bound from manual readings. The field readings, proximity,
terms, missing variables and archive availability require human review.
The program never fits or scores a model. A second Codex worker
independently checked the counts, recomputed the overlaps and
confirmed the Gulf ceiling across all 600 possible relative phases
of a minute on the forecast's 0.1 s grid.

**Search scope.** On 22 December 2026 I checked the project ledger,
open PRs including #1225, #1229 and #1233, GitHub, public archive
metadata and field papers. Two [DataCite queries](../../SOURCES.md#s1230d-dataset-search)
returned 457 and 37 records, 479 distinct DOI strings. They
include versions and irrelevant matches. I followed plausible field
leads. Search results can change and private or unindexed records may
exist. To compare a fresh search with the [recorded DOI hashes](../../SOURCES.md#s1230d-dataset-search),
run the following stand-alone check.

```sh
python3 -I - <<'PY'
import hashlib, json, urllib.parse, urllib.request
term = '("sperm whale" OR "sperm whales" OR "Physeter macrocephalus")'
terms = '(DTAG* OR tagged OR tagging OR buzz* OR acceleromet* OR "fluke" OR "multi-sensor" OR "biologging")'
seen = set()
for q in ['titles.title:' + term, term + ' AND ' + terms]:
    args = {'query': q, 'resource-type-id': 'dataset', 'page[size]': 1000}
    url = 'https://api.datacite.org/dois?' + urllib.parse.urlencode(args)
    with urllib.request.urlopen(url, timeout=60) as f:
        page = json.load(f)
    ids = sorted(r['id'].lower() for r in page['data'])
    assert len(ids) == page['meta']['total'], 'Check pagination'
    print(len(ids), hashlib.sha256(''.join(i+'\n' for i in ids).encode()).hexdigest())
    seen.update(ids)
print('Distinct DOIs', len(seen))
PY
```
