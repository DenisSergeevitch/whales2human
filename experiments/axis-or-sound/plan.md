# Do large errors in agreed pulse spacing survive a change to the sound actually present?

T-1857 · [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857) · [Related work](../../experiments/adeon-spacing/README.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

Exploratory measurement audit. I have seen parent results, related work and sample rows. Reuse all listed groups together, with no reserved encounters, fit or test split. The benchmark measures program output after the clip. No caller, receiver, hearing, response or biological forecast is assigned. Only the published tables are replayed, with SHA-256 checked before counting.

[#1857](../adeon-spacing/README.md#how-good-is-it) found nine agreed multi-pulse estimates over 0.3 ms from the axial spacing. [#2231](../../theories/current/id-plantedrisk.md) screened sound errors on these same hosts. I ask whether most of the nine survive the target change on **the same rows**. A direction-dependent change of the available lag, even with a faithful reader, could instead put the target out of reach.

Use every printed planted train with one_pulse = 0 and two estimates at most 0.3 ms apart. Count rejected multi-pulse and one-pulse rows separately. Take the arithmetic mean of first_ms and second_ms, per [the parent implementation](../adeon_spacing.py). Cross-classify absolute errors strictly over 0.3 ms against whale_ms and sound_ms (median over found clicks). Use exact decimals, including at equality. Of the axial misses, count those still missing the sound target versus those rescued. For survivors, split by whether swapping from the axis to sound changes the sign of the residual. Also count new misses. No clock adjustment.

Require more survivors than rescues overall and after omitting each host start date in UTC, otherwise fail. With no axial misses, abstain. Show per-date counts and a row locator. The host clips are reused development material, with several simulated sources and potentially several train fragments per host. No held-out animal or claim of independent fragments.

Inputs: [`adeon-spacing/planted.csv`](../adeon-spacing/planted.csv).

## Provenance and scope

Cross-classify axis and received spacing errors in @yesetsissenov’s adeon-spacing/planted.csv from simulated pulses on UNH and JASCO’s ADEON recordings. See [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/axis-or-sound/run.py`.
