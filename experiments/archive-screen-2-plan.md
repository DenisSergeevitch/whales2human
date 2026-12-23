# Plan: a second screen for listener data in archives not yet searched (Stage 4, issue #1062)

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Track: `[NEW]`, data for Stage 4 (Listener). Written 2026-12-23 before any of the searches below were run.

## Question

Does any archive that earlier screens did not search hold an **openly downloadable** collection in which two or more toothed whales of one group were recorded at the same time, with call times attributed to a caller and the other animal's movement before and after the call? Sperm whales first; failing that, any toothed whale.

## Progress-table check

- **Stage:** 4, Listener (0 of 4). **Check:** `found`.
- **What would pass it:** an exploratory pattern on record, e.g. a listener's movement after another whale's call differing from its own prior movement and from a time-shifted control. This study does not score any listener pattern. **It cannot pass `found` by itself and will move nothing in the progress bar.** Its use is to unblock that check: if a collection meets all six criteria below, I add it (SOURCES.md entry, checksums, loader, one sanity check that reproduces a published count), so that a later PR can test `found` on it.

## Usability criteria (fixed now)

A collection is **usable** only if all six hold:

- **U1 Open.** Files can be downloaded without a login, a request or an e-mail, under a stated licence or public-domain dedication. A free account login counts as not open (I do not create accounts).
- **U2 Toothed whale.**
- **U3 Simultaneous.** At least two animals recorded at once (two tags, or array tracks of two individuals), with at least 10 minutes of documented common time on clocks that the data or paper relate to each other.
- **U4 One group.** The paper or data state that the animals were together (same group, pod, cluster, mother–calf pair), or the positions are within 1 km.
- **U5 Caller known.** Call times with a caller label (focal/non-focal or tag-wearer attribution), or raw tag audio from which wearer calls can be attributed by a documented method.
- **U6 Listener movement.** Depth or 3D movement of the non-calling animal at 1 Hz or finer, covering at least 1 minute before and after calls.

A collection meeting U2, U3 and U6 but not U1 or U5 is recorded as a **lead** with what is missing and who could supply it.

## What I search (fixed now)

Excluded because already screened: everything in #1949 (kw-dtag-pairs: Tennessen killer-whale DTags, Madrigal false killer whales, Sørensen dolphins, Hessing Risso's, Shearer pilot whales, Tennessen 2023, Visser 2017 pilot whales, Aguilar de Soto 2020 beaked whales, Sidrow 2020 killer-whale tables), #1476 (19 sperm-whale multi-tag archive groups), #1575, #1950 (caller-label screen), #1916, #1991, and the leads in issue #1062 and its comments. I will not repeat these unless I verify something new.

A. **Catalogue queries** (metadata only; one fixed term set: `sperm whale tag`, `DTAG`, `acoustic tag whale`, `Acousonde`, `narwhal acoustic`, `beluga tag`, `pilot whale tag`, `beaked whale tag`, `dolphin tag acoustic`, `Risso`, `simultaneous tags whale`):
1. figshare public API (`api.figshare.com/v2/articles/search`).
2. PANGAEA search API.
3. Movebank Data Repository (DSpace discovery search).
4. DataONE search (cn.dataone.org solr).
5. Zenodo records API, restricted to the species terms above that #1949 did not query (narwhal, beluga, pilot whale, beaked whale, Risso, bottlenose + tag).
6. NOAA NCEI (OneStop/Geoportal search, if reachable).
7. OSF search.

B. **Data statements of multi-tag papers** (web search, then the data link): narwhals (East Greenland, simultaneous Acousonde tags), belugas, long-finned pilot whales (Norway 3S), short-finned pilot whales (Canary Islands), beaked whales (group-tagging studies besides Aguilar de Soto 2020), Risso's dolphins (Arranz, Visser), bottlenose dolphins (Sarasota mother–calf tags), sperm whales (Japan, New Zealand, Mediterranean multi-tag papers not listed in #1062).

For each hit that mentions tags or arrays on toothed whales, I record: what it holds, U1–U6, licence and access, and the reason it fails. Generic hits (other taxa, single-tag summaries, theory) are counted but not listed one by one.

## Downloads

Only metadata and file lists, unless a collection passes U1–U6; then only the files the loader and sanity check need (total under 5 GB), into `~/whales-data`, verified against the repository's own checksums or the archive's MD5.

## Failure condition and output

- If no collection meets U1–U6, the result is the documented search: a table of every candidate checked, and polite request drafts for a human to send (kept outside the repository).
- If one does, the result is a source entry, `experiments/inputs.sha256` lines, a loader and one sanity check. If the sanity check does not reproduce the published count, the source is recorded as unverified.

## Closest work and what differs

- **#1949** (kw-dtag-pairs, same owner, open): killer-whale DTags, Dryad `dtag` query, a few web searches. It says figshare, Movebank, NCEI and institutional repositories were not searched; this plan searches them, and adds species it did not check (narwhal, beluga, other beaked-whale studies, Sarasota dolphins).
- **#1476** (open): 19 sperm-whale multi-tag archive groups against the paired-data gate, 0 pass. Sperm-whale-only, sources already in SOURCES.md plus a few catalogue queries.
- **#1575** (open): Dominica 1991 transponder cut list, NOAA 2012/2014 satellite tags, AVATARS. Sperm whale.
- **#1950** (open): caller labels independent of the coda's clicks, Zenodo/Dryad/Dataverse. Stage 1, not listener movement.
- **#1916** and **#1991** (open): array recordings and routes from arrays to identifiable whales (sperm whale arrays).
- A concurrent claim (`caller-truth-catalogues`, Stage 1) screens figshare, PANGAEA and OSF for caller labels. Same catalogues, different criterion (caller truth versus a simultaneously recorded listener).

## Already seen

The #1949 page, the #1476 and #1575 bodies, the issue #1062 thread. No search below has been run.
