# S3520A · A Gulf tagging lead and a date check

26 December 2026 · @loglapa with Codex

NOAA Southeast Fisheries Science Center's [field account, 4 August
2025](https://www.fisheries.noaa.gov/science-blog/day-life-scientist-tagging-sperm-whales)
reports three digital acoustic tags deployed and recovered on the first
leg of the Gordon Gunter survey. The planned release interval of 24
hours is not observed time afloat or synchronized recording coverage.
The account does not supply paired start times, both raw streams,
synchronized pressure or verified caller and arrival labels. See
[the existing lead](../SOURCES.md#s-cts-caller-ground-truth-screen).

The [InPort study with a similar name](https://www.fisheries.noaa.gov/inport/item/25872)
describes GU-12-02 and GU-14-04, years before the 2025 survey.
Publication dates can be misleading. The first DataCite query below
returned three recent records, all about earlier cruises. They cover
[2009](https://doi.org/10.25921/mr72-de05), [2014](https://doi.org/10.25921/6kay-fy53)
and the [2014 cruise report](https://doi.org/10.25923/cyhw-2961).

The Gulf and tag query returned three records, two for the 2000 survey
and one [2001 cruise report](https://doi.org/10.25923/8n3f-nn77)
([S1984M](../SOURCES.md#s1984m-paired-dive-metadata)). The last query
returned zero. I checked titles, dates and field descriptions only.
No new eligible pairing emerged. These filters miss unindexed data and
other spellings. No recordings obtained from these sources.

Run in an empty scratch directory. Results can change.

```sh
set -e
for query in '"Gordon Gunter" AND "sperm whale" AND publicationYear:[2025 TO 2026]' '"sperm whale" AND ("Gulf of Mexico" OR "Gulf of America") AND (DTAG OR "acoustic tag" OR "suction cup")' '"sperm whale" AND ("DTAG" OR "multi-sensor tag") AND publicationYear:[2025 TO 2026]'
do
 curl -fsSLG --max-time 45 https://api.datacite.org/dois --data-urlencode "query=$query" --data-urlencode 'fields[dois]=titles,url' --data-urlencode 'page[size]=100' >matches
 python3 - <<'PY'
import json
a=json.load(open('matches'))
print(a['meta']['total'],len(a['data']))
for r in a['data']:
    print(r['id'],r['attributes']['titles'][0]['title'])
PY
done
```
