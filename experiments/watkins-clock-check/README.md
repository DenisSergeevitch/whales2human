# T-2881 · 84015’s two-second discrepancy points to a chance match in its busiest second

[Report](../../theories/current/watkins-clock-check.md) · [Original plan](plan.md) · [Program](check.py) · [Expected output](result.txt)

## Original score on the pre-correction tables

Use Python 3.10+ from the repository root. Save the following pinned inputs without changes in INPUT. The program verifies their SHA-256 values.

- [located.csv](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/located.csv) from #2823
- [w04-order-align-anchors.csv](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) from #2095

```sh
python3 -I experiments/watkins-clock-check/check.py INPUT
```

Expect one joint flag on 84015 (19840134), none on 90040, one abstention on 94002. The sign is 1–2 minus 3–4. This reuses the existing placements and anchor times without distributing them.

## Post-score check requested in [review](https://github.com/DenisSergeevitch/whales2human/pull/2881#pullrequestreview-6508114743)

Keep the original inputs. Add [located-corrected.csv](https://github.com/maxim-k/whales2human/blob/0e14c2f77277d0ffd2e18758065ed37976f7437f/experiments/watkins-starts/located-corrected.csv) from #2823 to INPUT. Use [84015_12.csv.gz and 84015_34.csv.gz](https://github.com/DenisSergeevitch/whales2human/tree/521a257ad72961fa30724b2b3aeed4e64f53ff01/experiments/watkins-masters/clicks) from the pinned main revision in the second directory. Both scripts check file digests. No workbook or audio is needed for this comparison.

```sh
python3 -I experiments/watkins-clock-check/after.py INPUT experiments/watkins-masters/clicks
```

[Program](after.py) · [Expected output](after.txt). The 597 s bin has 176 detections. Five source codes contribute to the early 1–2 match. All five later clicks are from source 81. Two of their offsets must miss 1 ms given the reconstructed 3–4 anchor. The corrected file has 38 shared IDs on 84015. The original score remains tied to the archived input.

[S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) · William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. William A. Watkins and colleagues made the recordings. Non-commercial use only. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero and Whitehead (2022), coda annotations, CC BY 4.0. [@ponikarovskii #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) produced the delay and source estimates. [@maxim-k #2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) matched marked coda gaps to those times. These are reused derived measurements. No recordings or input tables redistributed. [@vsem-azamat #2095](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) matched coda times on the same recordings using another detector. This is a comparison to other derived marks, with no independent timing labels.
