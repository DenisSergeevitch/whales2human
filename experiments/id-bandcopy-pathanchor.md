# A clock from other recordings puts all 447 scorable partners in the window

[Plan](id-bandcopy-pathanchor-plan.md) · [Code](id-bandcopy-pathanchor.py) · [Date, tag pair and exclusion counts](id-bandcopy-pathanchor.csv)

The nearest start disagreed with the catalogue **31 times in 447**. Prefix alignment alone agreed on all 422 issued choices, withholding 25. Requiring both last clicks retained 362 of those agreements. The planned comparison against nearest time passes, but the suffix check removed **60 agreements and no further disagreements**. No independent accuracy or physical identification follows. The catalogue itself selected pairs using clocks and coincident clicks.

## Whole-recording exclusion

For each A row in seven lexicographic tag pairs, exclude its entire A REC. Use at least three remaining unique catalogue links on that tag pair. Add the median first-mark lag to the query clock. Every B start within one second enters, without supplying the target B recording or bout. Full results count 977 queries on 795 different A rows because a tag can have two counterparts. Thirteen queries lacked calibration, including eight with unique partners.

| Unique links | Calibrated / total | Single / multiple | Nearest agreements / choices | Prefix agreements / choices | After confirmation |
|---|---:|---:|---:|---:|---:|
| April 29, 2014 |94/94|78 / 16|94/94|90/90|79/79|
| March 19, 2015 |19/27|10 / 9|18/19|17/17|11/11|
| March 31, 2015 |254/254|137 / 117|228/254|237/237|201/201|
| April 1, 2015 |70/70|29 / 41|66/70|68/68|62/62|
| May 12, 2016 |10/10|10 / 0|10/10|10/10|9/9|
| All |447/455|264 / 183|416/447|422/422|362/362|
| Without March 31 |193/201|127 / 66|188/193|185/185|161/161|

The eight unsupported links were all three sw078a/b and all five sw078b/c. On the 183 multi-start windows nearest time agreed 152 times, prefix 170 and confirmation 130. Confirmation retained 16 agreements missed by nearest time and lost 38 of its agreements there. On singletons nearest time necessarily agreed 264 times. Prefix retained 252 and confirmation 232. Across all calibrated unique links, two A prefixes were too short, one best score was below two, three had candidate ties and 19 had alignment ties. One suffix was unavailable and 59 failed confirmation.

**B overlap checks.** No candidate B row or REC occurred in the corresponding calibration links. No unique target B row or REC occurred there either. Both overlap exclusions reproduce the calibrated counts. This check is retrospective. Later records can supply calibration, and the original catalogue used the same recordings. Different REC identifiers do not verify independent acoustic events.

## Missing catalogue links

Among 516 unlisted A queries, 513 had calibration, 508 of these had empty windows, and only five had choices. Nearest time selected five. Three lacked usable A prefixes, one lacked a usable B prefix and one had weak support. None issued a prefix choice. Among six ambiguous queries four calibrated, two had an available candidate and one passed the prefix but failed confirmation. Unlisted and ambiguous choices have no accuracy label. Five unlisted opportunities with candidates cannot establish rejection performance.

## Relation to previous work and replay

[#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) compared caller rules within linked views. [Pathabsent](id-centre-pathabsent.md) supplied the catalogue bout, artificially removed a reference and tested confirmation. Here the roster uses only the transferred clock. Reconstruct prefixes from positive finite gaps excluding the final two original arrivals. Require a unique highest support of at least two with one maximizing increasing correspondence, lag spread ≤2 ms. Confirm when both withheld arrivals match its midrange lag within 1 ms. The [#3074 catalogue](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.md) already used the full timing pattern. Independently calibrated receivers and independently established pairings are needed next.

Run `python -IB experiments/id-bandcopy-pathanchor.py ../inputs` using [the pinned inputs](id-bandcopy-pathorder.md). CSV columns with target or hit information are blank for queries without a unique catalogue partner. Overlap controls restrict calibrated queries, including empty windows where applicable. Exploratory [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) analysis for @alitsvin with Codex, using Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project observations and @lemonleks' pairing catalogue. No input tables redistributed.
