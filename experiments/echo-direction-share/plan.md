# How much of the post-call echo contrast comes from direction among moving fits rather than the share that move?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386), [#5218](https://github.com/DenisSergeevitch/whales2human/pull/5218), [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746) and the [question guide](../../theories/current/dive-intention.md).

#4386 found an excess of downward fits. #5218 equalized counts for steep echoes. Here ask an accounting question for the original net score. More signed fits could raise a positive net even at fixed directional balance. Reuse both panels separately, without claiming independent replication. No specific caller, listener or direct-path assignment. Missing fits may reflect masking and moving nearer can mimic descent.

Use group-turns/new and known. As in #4386 take whole=1 moments with moment 0 for the selected call and all other printed moments as controls. Require the call and at least five controls. Echo pieces centred in (360,1080] seconds after each moment count as sinking for slopes ≥0.3 ms/s and rising for ≤−0.3. From printed counts S, R, L use activity a=(S+R)/(S+R+L+3) and direction q=(S−R)/(S+R). For no signed pieces q is undefined. The product equals net even then.

For each call c and control b give direction half (a_c+a_b)(q_c−q_b) and activity half (q_c+q_b)(a_c−a_b). These contributions sum to the net difference. Average over controls within encounter, then encounters equally. First use q=0 where undefined. Then permit any value in [−1,1] per undefined moment, fixed across appearances. Coefficients are nonnegative at calls and nonpositive at controls, so taking opposite endpoints bounds the directional contribution. Check net independently and verify by algebraic interval widths. Test whether the lower bound accounts for over half of positive net in each panel and after omitting any deployment or any UTC date touched by a selected call’s [−68,+72] minute record (clock in Unix seconds). Report failed panels and opposing encounters. Overlapping control windows and uncertain path continuity preclude treating fits as independent whales.

## Reproduction

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI via NOAA NCEI) via @Tenischev’s #4386 moments and encounters. Decompose the net score change and bound missing directional shares. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [group-turns/new/encounters.csv](../group-turns/new/encounters.csv), SHA-256 `2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58`
- [group-turns/known/encounters.csv](../group-turns/known/encounters.csv), SHA-256 `f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed`
- [group-turns/new/moments.csv](../group-turns/new/moments.csv), SHA-256 `7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0`
- [group-turns/known/moments.csv](../group-turns/known/moments.csv), SHA-256 `f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de`

From the repository root run `python3 -I experiments/echo-direction-share/analysis.py` with Python 3.11 and the standard library. No manual selection.
