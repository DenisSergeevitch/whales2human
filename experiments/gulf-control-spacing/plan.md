# Can any largest set of separated comparison windows erase the Gulf post-call difference?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386), [#5908](https://github.com/DenisSergeevitch/whales2human/pull/5908), [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746) and the [question guide](../../theories/current/dive-intention.md).

#4386 compares the 12 minutes from 6 to 18 after the call to 26 control moments usually only three minutes apart. #5908 changed the location of the response window. Hold it fixed here. A single unusual stretch can enter several controls. Test all largest subsets on which no two control outcomes share piece centres, including selections most hostile to the contrast.

Use new and known separately as spent data. Keep whole=1 moments, requiring the selected call at zero and at least five usable other moments. Recompute net (sinking−rising)/(sinking+rising+level+3), using #4386 pieces centred in (moment+360,moment+1080] s. Positive slopes at least 0.3 ms/s count as sinking, negative at most −0.3 as rising. Include zero-fit windows as in the parent. No missing moment imputed. The selected call is the anchor. Within each encounter retain controls separated from zero and each other by ≥720 s, maximize their number, then bound their average net over all largest subsets. Subtract from the call score. Repeat at ≥780 s to allow an additional minute for the fitted pieces themselves. Compare with all original controls.

Report bounds averaged equally across encounters, count reversals and choices, and check by enumeration against interval scheduling. Require strictly positive lower bounds on both panels under both gaps and omitting each recording date in turn (drop every encounter whose 68 min before to 72 min after clock, Unix seconds, touches that UTC date). Test also a single grid phase shared by every encounter, retaining all controls with moment/180 congruent to j modulo 4 for j=0..3 where each phase exists. This last check is descriptive. No source or listener assignment, no acoustic outcome inferred beyond fitted paths. Disjoint windows can share whales, behaviour and conditions.

## Reproduction

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI via NOAA NCEI) via @Tenischev’s #4386 encounter and moment tables. Optimize control selection subject to distinct outcome windows. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [group-turns/new/encounters.csv](../group-turns/new/encounters.csv), SHA-256 `2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58`
- [group-turns/known/encounters.csv](../group-turns/known/encounters.csv), SHA-256 `f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed`
- [group-turns/new/moments.csv](../group-turns/new/moments.csv), SHA-256 `7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0`
- [group-turns/known/moments.csv](../group-turns/known/moments.csv), SHA-256 `f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de`

From the repository root run `python3 -I experiments/gulf-control-spacing/analysis.py` with Python 3.11 and the standard library. No manual selection.
