# The fourth lag agrees in 36 of 37 Gulf prefixes

[Plan](id-echofolds-plan.md) · [Code](id_echofolds.py) · [Counts and omission ranges](id-echofolds.csv)

Of 114 Gulf pairs starting less than half a second apart, **37**
meet the [Pacific three-click criterion](id-echotail-plan.md).
The next lag stays within 0.75 ms of the frozen median in 36.
These prefixes span 74 distinct calls, 20 files, 12 UTC days and
six deployments. Removing a deployment leaves at least 22/23
agreement and removing a date at least 25/26. Both fourth clicks
follow both thirds in 36 pairs, all agreeing.

| Catalogue | Near pairs | Fourth hits / passing | After 1 ms veto | After veto and disjoint selection |
|---|---:|---:|---:|---:|
| Gulf | 114 | 36/37 | 36/37 | 36/37 |
| Pacific | 38 | 15/16 | 15/16 | 14/15 |
| Pacific after removing four faint calls | 37 | 15/16 | 15/16 | 14/15 |
| Pacific with corrected detector | 39 | 17/18 | 17/18 | 16/17 |

The veto checks **all** listed marks, including later ones. Disjoint
selection then takes the earliest available pair within each band,
before testing lags. This reduces Gulf near pairs to 106, preserving
all 37 passing prefixes. Of 512 Gulf pairs starting 1–3 seconds apart,
two pass and neither continues. Only one passes among the 362 disjoint
controls. Even after selection the two bands share 35 calls across
the Gulf lists, with 33 files in common. This is too little conditional
control support for a reliable false-match rate. Disjoint rows can
still come from one acoustic event. No physical source is verified.

The Gulf recordings are geographically separate but previously used
in [#2975](../discoveries/distil-echoes.md). The [Gulf finder](gulf-fast-start/plan.md)
selected calls using later gaps. Withholding click four from lag
estimation cannot undo this selection. The Pacific [correction](distil-echoes/faint.py)
replaces ten removed calls with twelve additions, independently of
the faint-call check. These changes do not correct Gulf detector noise.

Run `python3 -IB experiments/id_echofolds.py` from the repository root.
The script checks hashes of the [Gulf table](gulf-fast-start/calls.csv)
and three Pacific tables, reading missing tracked files from HEAD in
a sparse checkout. Credit to @Tenischev for the catalogues, BOEM,
Cornell and WHOI for [SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)
and NOAA Fisheries for [SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality).
Neither Gulf practice deployment dep01_s6 nor S9 files from 2 April
2020 onward occur. Omission limits use only nonempty denominators.
