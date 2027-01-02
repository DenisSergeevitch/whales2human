Tables read from `plant.txt` and `checks.txt`.
A comparison finds the silence when its honest share is at least 800 of the 1,000 planted studies. A missing honest share does not find it.
The mark `not-a-power` is on a nominal share at .05 whose null has its lower 95% Wilson limit above 5%. That nominal share is not a power. The honest share of the same line is what the find rule reads.
A thinning pair is the cues as they are against the cues thinned at 240 s. The class is printed in `plant.txt` from the Wilson intervals at z = 3.29. An endpoint in common is an overlap. A missing honest share on either side is missing, and it is not a change.
The verdicts apply the predictions in `plan.md` as written. Right, wrong, or cannot be told.

## Checks

| Check | Lines | Result |
| --- | --- | --- |
| Check A | 180/180 | PASS |
| Gate | 8/8 | PASS |
| Check B | 208/208 | PASS |

The gate is the eight nearer-side rates of `Rf` at .05, Wilson interval at z = 2.734.

| World | Size | Cue list | Rf at .05 | Wilson, z = 2.734 | Gate |
| --- | --- | --- | --- | --- | --- |
| W0 | 7 | as they are | 109/2000 | 4.2208-7.0109 | PASS |
| W0 | 29 | as they are | 105/2000 | 4.0455-6.7877 | PASS |
| W1 | 7 | as they are | 83/2000 | 3.0918-5.5496 | PASS |
| W1 | 29 | as they are | 90/2000 | 3.3931-5.9457 | PASS |
| W0 | 7 | thinned at 240 s | 98/2000 | 3.7400-6.3958 | PASS |
| W0 | 29 | thinned at 240 s | 94/2000 | 3.5663-6.1711 | PASS |
| W1 | 7 | thinned at 240 s | 109/2000 | 4.2208-7.0109 | PASS |
| W1 | 29 | thinned at 240 s | 88/2000 | 3.3068-5.8327 | PASS |

## Cells

Sixteen planted cells. Each cell is 1,000 studies. The cue figure is the mean over those studies, from the cell header.

| Silence | World | Size | Cue list | Seeds | Cues |
| --- | --- | --- | --- | --- | --- |
| one in five | W0 | 7 | as they are | 100000-100999 | 1233.7 |
| one in five | W0 | 7 | thinned at 240 s | 100000-100999 | 197.2 |
| one in five | W0 | 29 | as they are | 102000-102999 | 5066.8 |
| one in five | W0 | 29 | thinned at 240 s | 102000-102999 | 814.0 |
| one in five | W1 | 7 | as they are | 104000-104999 | 1412.6 |
| one in five | W1 | 7 | thinned at 240 s | 104000-104999 | 207.7 |
| one in five | W1 | 29 | as they are | 106000-106999 | 5864.0 |
| one in five | W1 | 29 | thinned at 240 s | 106000-106999 | 859.0 |
| one in two | W0 | 7 | as they are | 108000-108999 | 1224.4 |
| one in two | W0 | 7 | thinned at 240 s | 108000-108999 | 195.8 |
| one in two | W0 | 29 | as they are | 110000-110999 | 5076.4 |
| one in two | W0 | 29 | thinned at 240 s | 110000-110999 | 814.6 |
| one in two | W1 | 7 | as they are | 112000-112999 | 1413.1 |
| one in two | W1 | 7 | thinned at 240 s | 112000-112999 | 206.6 |
| one in two | W1 | 29 | as they are | 114000-114999 | 5914.7 |
| one in two | W1 | 29 | thinned at 240 s | 114000-114999 | 856.9 |

## Headline cell and its 7-encounter twin

W0, one cue in five, cues as they are. The headline cell is 29 encounters. The twin is 7.

### Headline cell, W0, 29 encounters

| Comparison | Null at .05 | Nominal at .05 | Honest share | Cut | Finds |
| --- | --- | --- | --- | --- | --- |
| Ta | 121/2000 too-generous | 947/1000 not-a-power | 934/1000 finds | 0.039801 | yes |
| Tn | 117/2000 holds | 954/1000 | 940/1000 finds | 0.039801 | yes |
| S2 | 129/2000 too-generous | 948/1000 not-a-power | 919/1000 finds | 0.029851 | yes |
| S20 | 123/2000 too-generous | 950/1000 not-a-power | 914/1000 finds | 0.029851 | yes |
| Ck | 149/2000 too-generous | 952/1000 not-a-power | 933/1000 finds | 0.029851 | yes |
| In | 114/2000 holds | 951/1000 | 945/1000 finds | 0.039801 | yes |
| Me | 270/2000 too-generous | 972/1000 not-a-power | 904/1000 finds | 0.009950 | yes |
| Mp | 171/2000 too-generous | 996/1000 not-a-power | 989/1000 finds | 0.019900 | yes |
| Oh | 213/2000 too-generous | 966/1000 not-a-power | 894/1000 finds | 0.009950 | yes |
| Rf | 105/2000 holds | 944/1000 | 931/1000 finds | 0.039801 | yes |
| Mr | 222/2000 too-generous | 970/1000 not-a-power | 915/1000 finds | 0.009950 | yes |
| Zt | 86/2000 holds | 936/1000 | 943/1000 finds | 0.056208 | yes |

### Twin, W0, 7 encounters

| Comparison | Null at .05 | Nominal at .05 | Honest share | Cut | Finds |
| --- | --- | --- | --- | --- | --- |
| Ta | 123/2000 too-generous | 466/1000 not-a-power | 436/1000 | 0.039801 | no |
| Tn | 123/2000 too-generous | 465/1000 not-a-power | 435/1000 | 0.039801 | no |
| S2 | 125/2000 too-generous | 472/1000 not-a-power | 398/1000 | 0.029851 | no |
| S20 | 119/2000 holds | 471/1000 | 442/1000 | 0.039801 | no |
| Ck | 148/2000 too-generous | 528/1000 not-a-power | 399/1000 | 0.019900 | no |
| In | 120/2000 too-generous | 513/1000 not-a-power | 477/1000 | 0.039801 | no |
| Me | 268/2000 too-generous | 590/1000 not-a-power | 379/1000 | 0.009950 | no |
| Mp | 167/2000 too-generous | 661/1000 not-a-power | 506/1000 | 0.019900 | no |
| Oh | 189/2000 too-generous | 602/1000 not-a-power | 459/1000 | 0.019900 | no |
| Rf | 109/2000 holds | 384/1000 | 345/1000 | 0.039801 | no |
| Mr | 256/2000 too-generous | 627/1000 not-a-power | 419/1000 | 0.009950 | no |
| Zt | 81/2000 holds | 318/1000 | 360/1000 | 0.062202 | no |

## Honest share in every cell

One table per silence. A cell that finds the silence is marked. `missing` does not find it.

### One in five

| Comparison | W0, 7, as they are | W0, 7, thinned at 240 s | W0, 29, as they are | W0, 29, thinned at 240 s | W1, 7, as they are | W1, 7, thinned at 240 s | W1, 29, as they are | W1, 29, thinned at 240 s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ta | 436/1000 | 232/1000 | 934/1000 finds | 601/1000 | 678/1000 | 115/1000 | 1000/1000 finds | missing |
| Tn | 435/1000 | 252/1000 | 940/1000 finds | 613/1000 | 675/1000 | 103/1000 | 1000/1000 finds | missing |
| S2 | 398/1000 | 231/1000 | 919/1000 finds | 604/1000 | 679/1000 | 119/1000 | 1000/1000 finds | missing |
| S20 | 442/1000 | 224/1000 | 914/1000 finds | 645/1000 | 669/1000 | 115/1000 | 1000/1000 finds | missing |
| Ck | 399/1000 | 255/1000 | 933/1000 finds | 589/1000 | 710/1000 | 110/1000 | 1000/1000 finds | missing |
| In | 477/1000 | 273/1000 | 945/1000 finds | 645/1000 | 767/1000 | 222/1000 | missing | 551/1000 |
| Me | 379/1000 | 164/1000 | 904/1000 finds | 598/1000 | 707/1000 | 266/1000 | 1000/1000 finds | 838/1000 finds |
| Mp | 506/1000 | 291/1000 | 989/1000 finds | 821/1000 finds | 770/1000 | 414/1000 | 1000/1000 finds | 942/1000 finds |
| Oh | 459/1000 | 285/1000 | 894/1000 finds | 670/1000 | 722/1000 | 365/1000 | 1000/1000 finds | 879/1000 finds |
| Rf | 345/1000 | 197/1000 | 931/1000 finds | 630/1000 | 683/1000 | 318/1000 | 1000/1000 finds | 870/1000 finds |
| Mr | 419/1000 | 161/1000 | 915/1000 finds | 609/1000 | missing | 261/1000 | 1000/1000 finds | 838/1000 finds |
| Zt | 360/1000 | 195/1000 | 943/1000 finds | 628/1000 | 530/1000 | 123/1000 | 1000/1000 finds | 199/1000 |
| Finds of 12 | 0 | 0 | 12 | 1 | 0 | 0 | 11 | 5 |

### One in two

| Comparison | W0, 7, as they are | W0, 7, thinned at 240 s | W0, 29, as they are | W0, 29, thinned at 240 s | W1, 7, as they are | W1, 7, thinned at 240 s | W1, 29, as they are | W1, 29, thinned at 240 s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ta | 864/1000 finds | 787/1000 | 1000/1000 finds | 999/1000 finds | 980/1000 finds | 695/1000 | 1000/1000 finds | missing |
| Tn | 873/1000 finds | 801/1000 finds | 1000/1000 finds | 999/1000 finds | 987/1000 finds | 706/1000 | 1000/1000 finds | missing |
| S2 | 848/1000 finds | 781/1000 | 1000/1000 finds | 999/1000 finds | 988/1000 finds | 713/1000 | 1000/1000 finds | missing |
| S20 | 873/1000 finds | 786/1000 | 1000/1000 finds | 999/1000 finds | 986/1000 finds | 709/1000 | 1000/1000 finds | missing |
| Ck | 850/1000 finds | 786/1000 | 1000/1000 finds | 999/1000 finds | 996/1000 finds | 686/1000 | 1000/1000 finds | missing |
| In | 891/1000 finds | 817/1000 finds | 1000/1000 finds | 999/1000 finds | 995/1000 finds | 831/1000 finds | missing | 1000/1000 finds |
| Me | 865/1000 finds | 699/1000 | 1000/1000 finds | 999/1000 finds | 993/1000 finds | 877/1000 finds | 1000/1000 finds | 1000/1000 finds |
| Mp | 969/1000 finds | 889/1000 finds | 1000/1000 finds | 1000/1000 finds | 998/1000 finds | 965/1000 finds | 1000/1000 finds | 1000/1000 finds |
| Oh | 868/1000 finds | 811/1000 finds | 993/1000 finds | 999/1000 finds | 991/1000 finds | 932/1000 finds | 1000/1000 finds | 1000/1000 finds |
| Rf | 818/1000 finds | 759/1000 | 1000/1000 finds | 999/1000 finds | 994/1000 finds | 917/1000 finds | 1000/1000 finds | 1000/1000 finds |
| Mr | 875/1000 finds | 708/1000 | 1000/1000 finds | 999/1000 finds | missing | 873/1000 finds | 1000/1000 finds | 1000/1000 finds |
| Zt | 740/1000 | 679/1000 | 1000/1000 finds | 997/1000 finds | 844/1000 finds | 542/1000 | 1000/1000 finds | 996/1000 finds |
| Finds of 12 | 11 | 4 | 12 | 12 | 11 | 6 | 11 | 7 |

## How many of the twelve find the silence

| Silence | World | Size | Cue list | Find the silence |
| --- | --- | --- | --- | --- |
| one in five | W0 | 7 | as they are | 0/12 |
| one in five | W0 | 7 | thinned at 240 s | 0/12 |
| one in five | W0 | 29 | as they are | 12/12 |
| one in five | W0 | 29 | thinned at 240 s | 1/12 |
| one in five | W1 | 7 | as they are | 0/12 |
| one in five | W1 | 7 | thinned at 240 s | 0/12 |
| one in five | W1 | 29 | as they are | 11/12 |
| one in five | W1 | 29 | thinned at 240 s | 5/12 |
| one in two | W0 | 7 | as they are | 11/12 |
| one in two | W0 | 7 | thinned at 240 s | 4/12 |
| one in two | W0 | 29 | as they are | 12/12 |
| one in two | W0 | 29 | thinned at 240 s | 12/12 |
| one in two | W1 | 7 | as they are | 11/12 |
| one in two | W1 | 7 | thinned at 240 s | 6/12 |
| one in two | W1 | 29 | as they are | 11/12 |
| one in two | W1 | 29 | thinned at 240 s | 7/12 |

## Thinning pairs

Ninety-six pairs. Twelve comparisons, two worlds, two sizes, two silences. The intervals are the Wilson intervals of the honest shares at z = 3.29, as printed.

| World | Size | Silence | Comparison | Honest, as they are | Wilson z = 3.29 | Honest, thinned | Wilson z = 3.29 | Class |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 7 | one in five | Ta | 436/1000 | 38.5366-48.8004 | 232/1000 | 19.1096-27.8644 | thinned-lower |
| W0 | 7 | one in five | Tn | 435/1000 | 38.4390-48.7002 | 252/1000 | 20.9650-29.9661 | thinned-lower |
| W0 | 7 | one in five | S2 | 398/1000 | 34.8428-44.9756 | 231/1000 | 19.0171-27.7590 | thinned-lower |
| W0 | 7 | one in five | S20 | 442/1000 | 39.1226-49.4016 | 224/1000 | 18.3711-27.0200 | thinned-lower |
| W0 | 7 | one in five | Ck | 399/1000 | 34.9396-45.0767 | 255/1000 | 21.2444-30.2803 | thinned-lower |
| W0 | 7 | one in five | In | 477/1000 | 42.5560-52.8932 | 273/1000 | 22.9266-32.1595 | thinned-lower |
| W0 | 7 | one in five | Me | 379/1000 | 33.0077-43.0515 | 164/1000 | 12.9113-20.6083 | thinned-lower |
| W0 | 7 | one in five | Mp | 506/1000 | 45.4199-55.7672 | 291/1000 | 24.6182-34.0294 | thinned-lower |
| W0 | 7 | one in five | Oh | 459/1000 | 40.7871-51.1007 | 285/1000 | 24.0533-33.4072 | thinned-lower |
| W0 | 7 | one in five | Rf | 345/1000 | 29.7440-39.5879 | 197/1000 | 15.8959-24.1530 | thinned-lower |
| W0 | 7 | one in five | Mr | 419/1000 | 36.8803-47.0931 | 161/1000 | 12.6425-20.2835 | thinned-lower |
| W0 | 7 | one in five | Zt | 360/1000 | 31.1806-41.1192 | 195/1000 | 15.7137-23.9395 | thinned-lower |
| W0 | 29 | one in five | Ta | 934/1000 | 90.3243-95.5462 | 601/1000 | 54.9233-65.0604 | thinned-lower |
| W0 | 29 | one in five | Tn | 940/1000 | 91.0266-96.0311 | 613/1000 | 56.1374-66.2206 | thinned-lower |
| W0 | 29 | one in five | S2 | 919/1000 | 88.5926-94.3101 | 604/1000 | 55.2266-65.3507 | thinned-lower |
| W0 | 29 | one in five | S20 | 914/1000 | 88.0218-93.8916 | 645/1000 | 59.3906-69.2988 | thinned-lower |
| W0 | 29 | one in five | Ck | 933/1000 | 90.2079-95.4648 | 589/1000 | 53.7124-63.8970 | thinned-lower |
| W0 | 29 | one in five | In | 945/1000 | 91.6167-96.4303 | 645/1000 | 59.3906-69.2988 | thinned-lower |
| W0 | 29 | one in five | Me | 904/1000 | 86.8884-93.0464 | 598/1000 | 54.6203-64.7698 | thinned-lower |
| W0 | 29 | one in five | Mp | 989/1000 | 97.1767-99.5760 | 821/1000 | 77.7745-85.7381 | thinned-lower |
| W0 | 29 | one in five | Oh | 894/1000 | 85.7648-92.1914 | 670/1000 | 61.9488-71.6871 | thinned-lower |
| W0 | 29 | one in five | Rf | 931/1000 | 89.9754-95.3015 | 630/1000 | 57.8628-67.8588 | thinned-lower |
| W0 | 29 | one in five | Mr | 915/1000 | 88.1357-93.9755 | 609/1000 | 55.7324-65.8342 | thinned-lower |
| W0 | 29 | one in five | Zt | 943/1000 | 91.3801-96.2712 | 628/1000 | 57.6595-67.6664 | thinned-lower |
| W1 | 7 | one in five | Ta | 678/1000 | 62.7706-72.4482 | 115/1000 | 8.5854-15.2392 | thinned-lower |
| W1 | 7 | one in five | Tn | 675/1000 | 62.4622-72.1630 | 103/1000 | 7.5511-13.8991 | thinned-lower |
| W1 | 7 | one in five | S2 | 679/1000 | 62.8734-72.5432 | 119/1000 | 8.9327-15.6833 | thinned-lower |
| W1 | 7 | one in five | S20 | 669/1000 | 61.8462-71.5919 | 115/1000 | 8.5854-15.2392 | thinned-lower |
| W1 | 7 | one in five | Ck | 710/1000 | 66.0742-75.4761 | 110/1000 | 8.1530-14.6822 | thinned-lower |
| W1 | 7 | one in five | In | 767/1000 | 72.0302-80.7980 | 222/1000 | 18.1868-26.8085 | thinned-lower |
| W1 | 7 | one in five | Me | 707/1000 | 65.7633-75.1933 | 266/1000 | 22.2713-31.4299 | thinned-lower |
| W1 | 7 | one in five | Mp | 770/1000 | 72.3465-81.0753 | 414/1000 | 36.3943-46.5898 | thinned-lower |
| W1 | 7 | one in five | Oh | 722/1000 | 67.3201-76.6044 | 365/1000 | 31.6606-41.6285 | thinned-lower |
| W1 | 7 | one in five | Rf | 683/1000 | 63.2850-72.9230 | 318/1000 | 27.1719-36.8179 | thinned-lower |
| W1 | 7 | one in five | Mr | missing | missing | 261/1000 | 21.8041-30.9078 | missing |
| W1 | 7 | one in five | Zt | 530/1000 | 47.8031-58.1327 | 123/1000 | 9.2811-16.1263 | thinned-lower |
| W1 | 29 | one in five | Ta | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in five | Tn | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in five | S2 | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in five | S20 | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in five | Ck | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in five | In | missing | missing | 551/1000 | 49.8981-60.1927 | missing |
| W1 | 29 | one in five | Me | 1000/1000 | 98.9292-100.0000 | 838/1000 | 79.6082-87.2679 | thinned-lower |
| W1 | 29 | one in five | Mp | 1000/1000 | 98.9292-100.0000 | 942/1000 | 91.2620-96.1914 | thinned-lower |
| W1 | 29 | one in five | Oh | 1000/1000 | 98.9292-100.0000 | 879/1000 | 84.0951-90.8933 | thinned-lower |
| W1 | 29 | one in five | Rf | 1000/1000 | 98.9292-100.0000 | 870/1000 | 83.1012-90.1064 | thinned-lower |
| W1 | 29 | one in five | Mr | 1000/1000 | 98.9292-100.0000 | 838/1000 | 79.6082-87.2679 | thinned-lower |
| W1 | 29 | one in five | Zt | 1000/1000 | 98.9292-100.0000 | 199/1000 | 16.0783-24.3663 | thinned-lower |
| W0 | 7 | one in two | Ta | 864/1000 | 82.4417-89.5788 | 787/1000 | 74.1448-82.6406 | overlap |
| W0 | 7 | one in two | Tn | 873/1000 | 83.4319-90.3693 | 801/1000 | 75.6337-83.9217 | overlap |
| W0 | 7 | one in two | S2 | 848/1000 | 80.6936-88.1612 | 781/1000 | 73.5089-82.0893 | overlap |
| W0 | 7 | one in two | S20 | 873/1000 | 83.4319-90.3693 | 786/1000 | 74.0387-82.5488 | thinned-lower |
| W0 | 7 | one in two | Ck | 850/1000 | 80.9113-88.3392 | 786/1000 | 74.0387-82.5488 | overlap |
| W0 | 7 | one in two | In | 891/1000 | 85.4294-91.9332 | 817/1000 | 77.3449-85.3762 | thinned-lower |
| W0 | 7 | one in two | Me | 865/1000 | 82.5514-89.6669 | 699/1000 | 64.9356-74.4383 | thinned-lower |
| W0 | 7 | one in two | Mp | 969/1000 | 94.5353-98.2603 | 889/1000 | 85.2062-91.7607 | thinned-lower |
| W0 | 7 | one in two | Oh | 868/1000 | 82.8811-89.9308 | 811/1000 | 76.7020-84.8320 | overlap |
| W0 | 7 | one in two | Rf | 818/1000 | 77.4523-85.4667 | 759/1000 | 71.1882-80.0571 | overlap |
| W0 | 7 | one in two | Mr | 875/1000 | 83.6527-90.5442 | 708/1000 | 65.8669-75.2876 | thinned-lower |
| W0 | 7 | one in two | Zt | 740/1000 | 69.1967-78.2893 | 679/1000 | 62.8734-72.5432 | overlap |
| W0 | 29 | one in two | Ta | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | Tn | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | S2 | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | S20 | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | Ck | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | In | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | Me | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | Mp | 1000/1000 | 98.9292-100.0000 | 1000/1000 | 98.9292-100.0000 | overlap |
| W0 | 29 | one in two | Oh | 993/1000 | 97.7606-99.7835 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | Rf | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | Mr | 1000/1000 | 98.9292-100.0000 | 999/1000 | 98.7392-99.9922 | overlap |
| W0 | 29 | one in two | Zt | 1000/1000 | 98.9292-100.0000 | 997/1000 | 98.3909-99.9447 | overlap |
| W1 | 7 | one in two | Ta | 980/1000 | 95.9488-99.0232 | 695/1000 | 64.5223-74.0601 | thinned-lower |
| W1 | 7 | one in two | Tn | 987/1000 | 96.8956-99.4614 | 706/1000 | 65.6598-75.0991 | thinned-lower |
| W1 | 7 | one in two | S2 | 988/1000 | 97.0354-99.5195 | 713/1000 | 66.3853-75.7585 | thinned-lower |
| W1 | 7 | one in two | S20 | 986/1000 | 96.7571-99.4021 | 709/1000 | 65.9706-75.3818 | thinned-lower |
| W1 | 7 | one in two | Ck | 996/1000 | 98.2270-99.9107 | 686/1000 | 63.5940-73.2077 | thinned-lower |
| W1 | 7 | one in two | In | 995/1000 | 98.0679-99.8720 | 831/1000 | 78.8514-86.6397 | thinned-lower |
| W1 | 7 | one in two | Me | 993/1000 | 97.7606-99.7835 | 877/1000 | 83.8737-90.7189 | thinned-lower |
| W1 | 7 | one in two | Mp | 998/1000 | 98.5610-99.9725 | 965/1000 | 94.0362-97.9679 | thinned-lower |
| W1 | 7 | one in two | Oh | 991/1000 | 97.4645-99.6840 | 932/1000 | 90.0916-95.3832 | thinned-lower |
| W1 | 7 | one in two | Rf | 994/1000 | 97.9127-99.8294 | 917/1000 | 88.3639-94.1430 | thinned-lower |
| W1 | 7 | one in two | Mr | missing | missing | 873/1000 | 83.4319-90.3693 | missing |
| W1 | 7 | one in two | Zt | 844/1000 | 80.2588-87.8045 | 542/1000 | 48.9991-59.3110 | thinned-lower |
| W1 | 29 | one in two | Ta | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in two | Tn | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in two | S2 | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in two | S20 | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in two | Ck | 1000/1000 | 98.9292-100.0000 | missing | missing | missing |
| W1 | 29 | one in two | In | missing | missing | 1000/1000 | 98.9292-100.0000 | missing |
| W1 | 29 | one in two | Me | 1000/1000 | 98.9292-100.0000 | 1000/1000 | 98.9292-100.0000 | overlap |
| W1 | 29 | one in two | Mp | 1000/1000 | 98.9292-100.0000 | 1000/1000 | 98.9292-100.0000 | overlap |
| W1 | 29 | one in two | Oh | 1000/1000 | 98.9292-100.0000 | 1000/1000 | 98.9292-100.0000 | overlap |
| W1 | 29 | one in two | Rf | 1000/1000 | 98.9292-100.0000 | 1000/1000 | 98.9292-100.0000 | overlap |
| W1 | 29 | one in two | Mr | 1000/1000 | 98.9292-100.0000 | 1000/1000 | 98.9292-100.0000 | overlap |
| W1 | 29 | one in two | Zt | 1000/1000 | 98.9292-100.0000 | 996/1000 | 98.2270-99.9107 | overlap |

### Totals by class

| Class | Pairs |
| --- | --- |
| thinned-lower | 57 |
| thinned-higher | 0 |
| overlap | 25 |
| missing | 14 |
| pairs | 96 |

### Totals by size

| Size | thinned-lower | thinned-higher | overlap | missing | Pairs |
| --- | --- | --- | --- | --- | --- |
| 7 | 39 | 0 | 7 | 2 | 48 |
| 29 | 18 | 0 | 18 | 12 | 48 |

### Totals by size and silence

| Size | Silence | thinned-lower | thinned-higher | overlap | missing | Pairs |
| --- | --- | --- | --- | --- | --- | --- |
| 7 | one in five | 23 | 0 | 0 | 1 | 24 |
| 7 | one in two | 16 | 0 | 7 | 1 | 24 |
| 29 | one in five | 18 | 0 | 0 | 6 | 24 |
| 29 | one in two | 0 | 0 | 18 | 6 | 24 |

### Totals by world, size and silence

| World | Size | Silence | thinned-lower | thinned-higher | overlap | missing | Pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 7 | one in five | 12 | 0 | 0 | 0 | 12 |
| W0 | 7 | one in two | 5 | 0 | 7 | 0 | 12 |
| W0 | 29 | one in five | 12 | 0 | 0 | 0 | 12 |
| W0 | 29 | one in two | 0 | 0 | 12 | 0 | 12 |
| W1 | 7 | one in five | 11 | 0 | 0 | 1 | 12 |
| W1 | 7 | one in two | 11 | 0 | 0 | 1 | 12 |
| W1 | 29 | one in five | 6 | 0 | 0 | 6 | 12 |
| W1 | 29 | one in two | 0 | 0 | 6 | 6 | 12 |

## Nominal minus honest

Studies out of 1,000. The drop is the nominal share at .05 minus the honest share. `Me`, `Mp` and `Mr` sit beside `Ta`, `Tn`, `S2`, `S20` and `Rf`, in the headline cell and in the twin.

| Comparison | Headline nominal | Headline honest | Headline drop | Twin nominal | Twin honest | Twin drop |
| --- | --- | --- | --- | --- | --- | --- |
| Me | 972/1000 not-a-power | 904/1000 | 68 | 590/1000 not-a-power | 379/1000 | 211 |
| Mp | 996/1000 not-a-power | 989/1000 | 7 | 661/1000 not-a-power | 506/1000 | 155 |
| Mr | 970/1000 not-a-power | 915/1000 | 55 | 627/1000 not-a-power | 419/1000 | 208 |
| Ta | 947/1000 not-a-power | 934/1000 | 13 | 466/1000 not-a-power | 436/1000 | 30 |
| Tn | 954/1000 | 940/1000 | 14 | 465/1000 not-a-power | 435/1000 | 30 |
| S2 | 948/1000 not-a-power | 919/1000 | 29 | 472/1000 not-a-power | 398/1000 | 74 |
| S20 | 950/1000 not-a-power | 914/1000 | 36 | 471/1000 | 442/1000 | 29 |
| Rf | 944/1000 | 931/1000 | 13 | 384/1000 | 345/1000 | 39 |

## Predictions

Each line is one prediction from `plan.md`. The plan gave `Oh` no direction under thinning, so `Oh` has no fall line.

52 right, 3 wrong, 0 cannot be told, 55 predictions.

| Prediction | Verdict | Numbers |
| --- | --- | --- |
| Ta finds the silence in the headline cell | right | 934/1000 finds |
| Tn finds the silence in the headline cell | right | 940/1000 finds |
| S2 finds the silence in the headline cell | right | 919/1000 finds |
| S20 finds the silence in the headline cell | right | 914/1000 finds |
| Ck finds the silence in the headline cell | right | 933/1000 finds |
| In finds the silence in the headline cell | right | 945/1000 finds |
| Rf finds the silence in the headline cell | right | 931/1000 finds |
| Zt finds the silence in the headline cell | right | 943/1000 finds |
| Me finds the silence in the headline cell | right | 904/1000 finds |
| Mp finds the silence in the headline cell | right | 989/1000 finds |
| Mr finds the silence in the headline cell | right | 915/1000 finds |
| Oh does not find the silence in the headline cell | wrong | 894/1000 finds |
| Ta does not find the silence in the 7-encounter twin | right | 436/1000 |
| Tn does not find the silence in the 7-encounter twin | right | 435/1000 |
| S2 does not find the silence in the 7-encounter twin | right | 398/1000 |
| S20 does not find the silence in the 7-encounter twin | right | 442/1000 |
| Ck does not find the silence in the 7-encounter twin | right | 399/1000 |
| In does not find the silence in the 7-encounter twin | right | 477/1000 |
| Me does not find the silence in the 7-encounter twin | right | 379/1000 |
| Mp does not find the silence in the 7-encounter twin | right | 506/1000 |
| Oh does not find the silence in the 7-encounter twin | right | 459/1000 |
| Rf does not find the silence in the 7-encounter twin | right | 345/1000 |
| Mr does not find the silence in the 7-encounter twin | right | 419/1000 |
| Zt does not find the silence in the 7-encounter twin | right | 360/1000 |
| On the headline cell, the honest share of Ta falls when the cues are thinned at 240 s | right | 934/1000 to 601/1000, thinned-lower |
| On the headline cell, the honest share of Tn falls when the cues are thinned at 240 s | right | 940/1000 to 613/1000, thinned-lower |
| On the headline cell, the honest share of S2 falls when the cues are thinned at 240 s | right | 919/1000 to 604/1000, thinned-lower |
| On the headline cell, the honest share of S20 falls when the cues are thinned at 240 s | right | 914/1000 to 645/1000, thinned-lower |
| On the headline cell, the honest share of Ck falls when the cues are thinned at 240 s | right | 933/1000 to 589/1000, thinned-lower |
| On the headline cell, the honest share of In falls when the cues are thinned at 240 s | right | 945/1000 to 645/1000, thinned-lower |
| On the headline cell, the honest share of Rf falls when the cues are thinned at 240 s | right | 931/1000 to 630/1000, thinned-lower |
| On the headline cell, the honest share of Zt falls when the cues are thinned at 240 s | right | 943/1000 to 628/1000, thinned-lower |
| On the headline cell, the honest share of Me falls when the cues are thinned at 240 s | right | 904/1000 to 598/1000, thinned-lower |
| On the headline cell, the honest share of Mp falls when the cues are thinned at 240 s | right | 989/1000 to 821/1000, thinned-lower |
| On the headline cell, the honest share of Mr falls when the cues are thinned at 240 s | right | 915/1000 to 609/1000, thinned-lower |
| On the twin, the honest share of Ta falls when the cues are thinned at 240 s | right | 436/1000 to 232/1000, thinned-lower |
| On the twin, the honest share of Tn falls when the cues are thinned at 240 s | right | 435/1000 to 252/1000, thinned-lower |
| On the twin, the honest share of S2 falls when the cues are thinned at 240 s | right | 398/1000 to 231/1000, thinned-lower |
| On the twin, the honest share of S20 falls when the cues are thinned at 240 s | right | 442/1000 to 224/1000, thinned-lower |
| On the twin, the honest share of Ck falls when the cues are thinned at 240 s | right | 399/1000 to 255/1000, thinned-lower |
| On the twin, the honest share of In falls when the cues are thinned at 240 s | right | 477/1000 to 273/1000, thinned-lower |
| On the twin, the honest share of Rf falls when the cues are thinned at 240 s | right | 345/1000 to 197/1000, thinned-lower |
| On the twin, the honest share of Zt falls when the cues are thinned at 240 s | right | 360/1000 to 195/1000, thinned-lower |
| On the twin, the honest share of Me falls when the cues are thinned at 240 s | right | 379/1000 to 164/1000, thinned-lower |
| On the twin, the honest share of Mp falls when the cues are thinned at 240 s | right | 506/1000 to 291/1000, thinned-lower |
| On the twin, the honest share of Mr falls when the cues are thinned at 240 s | right | 419/1000 to 161/1000, thinned-lower |
| More of the twelve size-7 pairs separate, thinned-lower, than of the twelve size-29 pairs | wrong | W0, one cue in five: 12 of 12 at 7 encounters, 12 of 12 at 29 encounters |
| In the headline cell, Me loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 68; beside Ta 13, Tn 14, S2 29, S20 36, Rf 13 |
| In the headline cell, Mp loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | wrong | drop 7; beside Ta 13, Tn 14, S2 29, S20 36, Rf 13 |
| In the headline cell, Mr loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 55; beside Ta 13, Tn 14, S2 29, S20 36, Rf 13 |
| In the twin, Me loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 211; beside Ta 30, Tn 30, S2 74, S20 29, Rf 39 |
| In the twin, Mp loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 155; beside Ta 30, Tn 30, S2 74, S20 29, Rf 39 |
| In the twin, Mr loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 208; beside Ta 30, Tn 30, S2 74, S20 29, Rf 39 |
| In the headline cell, Mp's honest share lies below its nominal share at .05 | right | nominal 996/1000, honest 989/1000 |
| In the twin, Mp's honest share lies below its nominal share at .05 | right | nominal 661/1000, honest 506/1000 |
