# T01 | Does the 199c advantage survive comparable dive histories?

@TeaOwl with Codex. Exploratory sensitivity analysis of
[#100](https://github.com/DenisSergeevitch/whales2human/pull/100).
All outcomes already seen. Selected c because its gain was +5.17 m
on 20 cases vs −5.22 on 102 for a and −1.95 on 89 for b. No independent
test, no fitting or pooling with launch dates. One simultaneous tag day.

Reconstruct #100 from Isojunno et al. Dryad 10.5061/dryad.241m4
(zenodo.org/records/5014421, SHA-256
a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797).
Use Teloni et al. Table 1 UTC tag-on plus rounded elapsed seconds,
July 18 2005, 199a/b/c at 13:05:47, 14:43:15, 16:57:12.

At recipient minute t (depth >=50 m, adjacent depth rows through
two minutes each way), predict depth at t+120. For each other tag use
the last minute ending 60 to under 120 seconds earlier. Require both
depth edges, one marked buzz and one zero. Extrapolate half the prior
two-minute change, floor at zero. Move that estimate up to 10 m toward
each donor's mean edge depth. Require estimates >=10 m apart. Gain is
absolute error of their mean minus error choosing the marked donor.

Primary: match recipients by depth at t (50 to <200, 200 to <500,
>=500 m) and two-minute depth change (rise >=30 m, fall >=30 m,
otherwise level). In strata containing all three recipients, compare
c's mean gain with the average of a and b means, weighting strata by
retained c count. Expect c ahead. Show exclusions, raw effects, common
strata, individual misses and range dropping each c UTC hour in turn
(remove that hour from all tags and recompute). Dive phase or different
donor depth ordering could mimic a recipient difference.

Within recipient and stratum, rotate which donor buzzed through every
cyclic offset including zero in time order, keeping depths fixed.
Compare actual advantage with mean rotated advantage. Report movable
labels. Repeat requiring same deeper donor identity within each rotation
group as an ordering control. These are retrospective diagnostics.
Also redo matching after dropping prior motion toward the marked layer
(two-minute change times marked layer minus current depth positive).
Check a coarser phase-only match and the forecast choosing the donor
in B's prior direction (deeper if descending, shallower if ascending,
mean on zero change).

Require >=10 retained c cases across >=3 hours and >=5 cases each for
a and b. Nonpositive primary advantage with coverage fails the contrast.
Candidate only if c gains >=1 m, leads each other recipient, beats
the direction rule, advantage exceeds both rotation means by >=1 m
with >=5 movable c cases each and stays positive under each deletion
and sensitivity. Otherwise inconclusive. No interpretation as stable
individual traits or acoustic reception. Reproduce with
python -I experiments/recipient_contrast.py FILE. Independently recount.
