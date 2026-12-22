# Do clan labels still help when both libraries come from the same place and year?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#680](https://github.com/DenisSergeevitch/whales2human/pull/680)
found that historical openings of the same clan elsewhere beat
other clans locally. Even scrambled target labels left a substantial
advantage. We saw those outcomes before designing this challenge.
The two libraries might differ in year, place or collection method.
Here both arms must use exactly the same donor areas and years,
all outside the target area. No coda type or final length is given
to the forecast, unlike the matching in
[#659](https://github.com/DenisSergeevitch/whales2human/pull/659).
Clan labels can encode the very repertoire being scored. This tests
an archive classification without establishing an independent
caller, hearing, echoes or a behavioral response.

Use [Hersh et al. S02 v2](https://osf.io/download/9hwmj/?version=2),
SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Rebuild #680's 20 eligible area × clan × year target cells. Require
complete dates, known area and clan, unique (date, grpvar, coda_number),
four positive gaps within nclicks and ≥20 eligible calls per cell.
Each target must have strictly earlier same-clan donors elsewhere
and other-clan donors locally. Before seeing the opening, predict
the 27 shapes formed by three successive ratios below .90, .90 to
1.10 inclusive or above 1.10, using exact decimal comparisons.

For each target, use only earlier area-years **elsewhere** with
both that clan and at least one other eligible clan. Abstain if
none. At each such donor area-year compare its same-clan pool with
its pooled other clans. Use equal library size k = min(200, smaller
pool size). Average negative log2 probability of each observed shape
over all k-subsets in each arm by the hypergeometric distribution,
adding half a count per shape. Also score the union at the same k.
Average losses equally over available donor area-years, then over
calls per target date and equally over dates. Rebuild dropping GAL
targets only. Challenge by retaining just the most recent eligible
donor year for each target, averaging its eligible areas.

Give support, date losses, example misses, each target-date deletion,
each donor area-year deletion and 10,000 paired date bootstrap draws
conditional on history. Randomly exchange the two loss tables as
whole units per donor area-year, using one sign consistently across
targets. Use exact enumeration up to 16 blocks, else 9,999 random
signs and the observed assignment. This tests symmetry as a diagnostic.
Check independently and retain the prior result.

Require ≥8 target dates, ≥3 target clans and ≥3 donor area-years.
With support retire the matched prediction if the primary gain over
other clans is nonpositive. To advance require ≥.02 bits per call,
positive gain over the union, a positive 95% lower bootstrap limit,
a sign tail ≤.05 and positive gain on every deletion, the most recent
year check and ≥5 non-GAL target dates combined. Otherwise inconclusive.
No interpretation beyond the existing archive is warranted.
