# Does a louder planted train rescue both edges more often than it rescues detection?

T-1857 · [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857) · [Related work](../../experiments/adeon-trains/README.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

Exploratory measurement audit. I have seen parent results, related work and sample rows. Reuse all listed groups together, with no reserved encounters, fit or test split. The benchmark measures program output after the clip. No caller, receiver, hearing, response or biological forecast is assigned. Only the published tables are replayed, with SHA-256 checked before counting.

[#1857](../adeon-trains/README.md#how-good-is-it) counted trains that came back, while [#2236](../../theories/current/id-donortransfer.md) predicted splits. A train may be found in pieces but still span the right time. I expect a level increase to restore both boundaries more often, net of losses, than it restores detection. The rival is that stronger signals simply add detectable trains.

Use every (host, donor, donor_train) once at each of the five printed levels. Compare 15 dB (near the 16 dB median for untested trains) to the strongest 26 dB for the decision. Count a detection when pieces > 0. Require both absolute offsets ≤2 seconds as well for a timed detection, one maximum regular gap from the parent guide. The [parent program](../adeon_trains_quality.py) takes the first and last across all matching pieces. Use its printed precision and no clock shifts. Include complete misses as failures for both. Report 12, 18 and 22 dB for context, opposite changes, and the single-piece subset at 15 dB.

Score the number of additional timed detections less additional detections. A strict positive total must survive deleting each UTC recording start date, removing either role on that date, otherwise the prediction fails. An empty comparison is unresolved. The same ADEON hosts, donors and their repeated levels all remain in the audit. A date is not an independent animal or necessarily an encounter.

Inputs: [`adeon-trains/planted.csv`](../adeon-trains/planted.csv).

## Provenance and scope

Recount start and end errors in @yesetsissenov’s adeon-trains/planted.csv from UNH and JASCO’s ADEON archive, selected with the ADEON hourly labels. See [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/train-margins/run.py`.
