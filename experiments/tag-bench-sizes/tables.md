Tables read from `sizes.txt` and `checks.txt`.
Rf is usable at a world and a size when its null at .05 is not too generous. Too strict is usable. Too generous is not.
A size is enough for a silence in a world when Rf is usable there and its nominal share at .05 is at least 800 of 1,000.
The ladder is the sizes 7, 10, 14, 20 and 29, in that order. 29r is not on the ladder. The smallest enough size is the first that is enough, or not-by-29 when none is. The ladder is in order when each nominal count is at least the count of the size before it. An out-of-order ladder keeps every size.
Two 95% Wilson intervals overlap when they have a point in common, an endpoint included.
Tn, In, Zt and Mp are printed beside Rf and are not read for the question.
The verdicts apply the predictions in `plan.md` as written. Right, wrong, or cannot be told. A prediction that says about, and gives no band, is cannot be told. The named number is shown beside the count that came out.

## Checks

Check A is the four kept null cells, five comparisons. Check B is the eight kept planted cells, five comparisons.

| Check | Lines | Result |
| --- | --- | --- |
| Check A | 20/20 | PASS |
| Check B | 40/40 | PASS |

PASS lines: 60.

## Cells

Thirty-six planted cells. Each cell is 1,000 studies and 200 chance sets. The cue figure is the mean over those studies, from the cell header.

| Silence | World | Size | Seeds | Cues |
| --- | --- | --- | --- | --- |
| one in ten | W0 | 7 | 220000-220999 | 1231.4 |
| one in ten | W0 | 10 | 221000-221999 | 1733.9 |
| one in ten | W0 | 14 | 222000-222999 | 2450.4 |
| one in ten | W0 | 20 | 223000-223999 | 3471.2 |
| one in ten | W0 | 29 | 224000-224999 | 5064.3 |
| one in ten | W0 | 29r | 225000-225999 | 5059.8 |
| one in ten | W1 | 7 | 226000-226999 | 1415.3 |
| one in ten | W1 | 10 | 227000-227999 | 2041.1 |
| one in ten | W1 | 14 | 228000-228999 | 2837.8 |
| one in ten | W1 | 20 | 229000-229999 | 4045.1 |
| one in ten | W1 | 29 | 230000-230999 | 5854.7 |
| one in ten | W1 | 29r | 231000-231999 | 5856.8 |
| one in five | W0 | 7 | 100000-100999 | 1233.7 |
| one in five | W0 | 10 | 233000-233999 | 1750.0 |
| one in five | W0 | 14 | 234000-234999 | 2468.1 |
| one in five | W0 | 20 | 235000-235999 | 3484.7 |
| one in five | W0 | 29 | 102000-102999 | 5066.8 |
| one in five | W0 | 29r | 237000-237999 | 5104.7 |
| one in five | W1 | 7 | 104000-104999 | 1412.6 |
| one in five | W1 | 10 | 239000-239999 | 2007.3 |
| one in five | W1 | 14 | 240000-240999 | 2834.1 |
| one in five | W1 | 20 | 241000-241999 | 4062.7 |
| one in five | W1 | 29 | 106000-106999 | 5864.0 |
| one in five | W1 | 29r | 243000-243999 | 5903.8 |
| one in two | W0 | 7 | 108000-108999 | 1224.4 |
| one in two | W0 | 10 | 245000-245999 | 1752.9 |
| one in two | W0 | 14 | 246000-246999 | 2453.9 |
| one in two | W0 | 20 | 247000-247999 | 3500.6 |
| one in two | W0 | 29 | 110000-110999 | 5076.4 |
| one in two | W0 | 29r | 249000-249999 | 5102.9 |
| one in two | W1 | 7 | 112000-112999 | 1413.1 |
| one in two | W1 | 10 | 251000-251999 | 2013.2 |
| one in two | W1 | 14 | 252000-252999 | 2842.4 |
| one in two | W1 | 20 | 253000-253999 | 4034.8 |
| one in two | W1 | 29 | 114000-114999 | 5914.7 |
| one in two | W1 | 29r | 255000-255999 | 5856.4 |

## Ladders of Rf

Nominal share at .05, with the bench's 95% Wilson limits on that count. The null is the null of that world and size. It does not depend on the silence.

### W0, one in ten

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 141/1000 | 12.0801-16.3947 | 109/2000 holds | usable | not-enough |
| 10 | 195/1000 | 17.1630-22.0705 | 99/2000 holds | usable | not-enough |
| 14 | 248/1000 | 22.2232-27.5697 | 99/2000 holds | usable | not-enough |
| 20 | 344/1000 | 31.5204-37.3990 | 107/2000 holds | usable | not-enough |
| 29 | 452/1000 | 42.1395-48.2972 | 105/2000 holds | usable | not-enough |

Order: in. Smallest enough size: not-by-29.

### W1, one in ten

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 291/1000 | 26.3689-31.9910 | 83/2000 holds | usable | not-enough |
| 10 | 408/1000 | 37.7947-43.8757 | 93/2000 holds | usable | not-enough |
| 14 | 540/1000 | 50.9015-57.0679 | 78/2000 too-strict | usable | not-enough |
| 20 | 686/1000 | 65.6568-71.4008 | 83/2000 holds | usable | not-enough |
| 29 | 815/1000 | 78.9743-83.7846 | 90/2000 holds | usable | enough |

Order: in. Smallest enough size: 29.

### W0, one in five

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 384/1000 | 35.4354-41.4534 | 109/2000 holds | usable | not-enough |
| 10 | 479/1000 | 44.8177-50.9984 | 99/2000 holds | usable | not-enough |
| 14 | 662/1000 | 63.2111-69.0649 | 99/2000 holds | usable | not-enough |
| 20 | 822/1000 | 79.7073-84.4463 | 107/2000 holds | usable | enough |
| 29 | 944/1000 | 92.7976-95.6625 | 105/2000 holds | usable | enough |

Order: in. Smallest enough size: 20.

### W1, one in five

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 683/1000 | 65.3506-71.1093 | 83/2000 holds | usable | not-enough |
| 10 | 830/1000 | 80.5465-85.2009 | 93/2000 holds | usable | enough |
| 14 | 940/1000 | 92.3529-95.3104 | 78/2000 too-strict | usable | enough |
| 20 | 980/1000 | 96.9310-98.7016 | 83/2000 holds | usable | enough |
| 29 | 1000/1000 | 99.6173-100.0000 | 90/2000 holds | usable | enough |

Order: in. Smallest enough size: 10.

### W0, one in two

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 839/1000 | 81.4930-86.0476 | 109/2000 holds | usable | enough |
| 10 | 956/1000 | 94.1448-96.7062 | 99/2000 holds | usable | enough |
| 14 | 991/1000 | 98.2984-99.5258 | 99/2000 holds | usable | enough |
| 20 | 1000/1000 | 99.6173-100.0000 | 107/2000 holds | usable | enough |
| 29 | 1000/1000 | 99.6173-100.0000 | 105/2000 holds | usable | enough |

Order: in. Smallest enough size: 7.

### W1, one in two

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 994/1000 | 98.6972-99.7247 | 83/2000 holds | usable | enough |
| 10 | 999/1000 | 99.4357-99.9823 | 93/2000 holds | usable | enough |
| 14 | 1000/1000 | 99.6173-100.0000 | 78/2000 too-strict | usable | enough |
| 20 | 1000/1000 | 99.6173-100.0000 | 83/2000 holds | usable | enough |
| 29 | 1000/1000 | 99.6173-100.0000 | 90/2000 holds | usable | enough |

Order: in. Smallest enough size: 7.

## 29r beside 29

Both are Rf, nominal share at .05, same world and silence. 29r draws 29 encounters with replacement. Size 29 takes each encounter once. Overlap is the two nominal 95% Wilson intervals.

| Silence | World | 29 | 29 Wilson | 29r | 29r Wilson | Overlap |
| --- | --- | --- | --- | --- | --- | --- |
| one in ten | W0 | 452/1000 | 42.1395-48.2972 | 466/1000 | 43.5270-49.6990 | yes |
| one in ten | W1 | 815/1000 | 78.9743-83.7846 | 819/1000 | 79.3930-84.1628 | yes |
| one in five | W0 | 944/1000 | 92.7976-95.6625 | 920/1000 | 90.1533-93.5252 | yes |
| one in five | W1 | 1000/1000 | 99.6173-100.0000 | 999/1000 | 99.4357-99.9823 | yes |
| one in two | W0 | 1000/1000 | 99.6173-100.0000 | 1000/1000 | 99.6173-100.0000 | yes |
| one in two | W1 | 1000/1000 | 99.6173-100.0000 | 1000/1000 | 99.6173-100.0000 | yes |

## Is Rf usable

Twelve nulls, one per world and size. The three silences print the same null. Usable means the word is not too-generous.

| World | Size | Null at .05 | Wilson, z = 1.96 | Word | Usable |
| --- | --- | --- | --- | --- | --- |
| W0 | 7 | 109/2000 | 4.5378-6.5330 | holds | usable |
| W0 | 10 | 99/2000 | 4.0827-5.9900 | holds | usable |
| W0 | 14 | 99/2000 | 4.0827-5.9900 | holds | usable |
| W0 | 20 | 107/2000 | 4.4466-6.4246 | holds | usable |
| W0 | 29 | 105/2000 | 4.3555-6.3161 | holds | usable |
| W0 | 29r | 103/2000 | 4.2645-6.2075 | holds | usable |
| W1 | 7 | 83/2000 | 3.3602-5.1156 | holds | usable |
| W1 | 10 | 93/2000 | 3.8109-5.6630 | holds | usable |
| W1 | 14 | 78/2000 | 3.1361-4.8406 | too-strict | usable |
| W1 | 20 | 83/2000 | 3.3602-5.1156 | holds | usable |
| W1 | 29 | 90/2000 | 3.6754-5.4991 | holds | usable |
| W1 | 29r | 92/2000 | 3.7657-5.6084 | holds | usable |

## Nulls of the five comparisons

Count of 2,000 at .05, and the bench's word. The null does not depend on the silence. Tn, In, Zt and Mp are printed beside Rf and are not read for the question.

| World | Size | Tn | In | Zt | Mp | Rf |
| --- | --- | --- | --- | --- | --- | --- |
| W0 | 7 | 123/2000 too-generous | 120/2000 too-generous | 81/2000 holds | 167/2000 too-generous | 109/2000 holds |
| W0 | 10 | 96/2000 holds | 110/2000 holds | 84/2000 holds | 156/2000 too-generous | 99/2000 holds |
| W0 | 14 | 113/2000 holds | 107/2000 holds | 85/2000 holds | 159/2000 too-generous | 99/2000 holds |
| W0 | 20 | 99/2000 holds | 100/2000 holds | 91/2000 holds | 170/2000 too-generous | 107/2000 holds |
| W0 | 29 | 117/2000 holds | 114/2000 holds | 86/2000 holds | 171/2000 too-generous | 105/2000 holds |
| W0 | 29r | 111/2000 holds | 105/2000 holds | 91/2000 holds | 165/2000 too-generous | 103/2000 holds |
| W1 | 7 | 184/2000 too-generous | 170/2000 too-generous | 75/2000 too-strict | 247/2000 too-generous | 83/2000 holds |
| W1 | 10 | 189/2000 too-generous | 188/2000 too-generous | 82/2000 holds | 225/2000 too-generous | 93/2000 holds |
| W1 | 14 | 182/2000 too-generous | 215/2000 too-generous | 81/2000 holds | 233/2000 too-generous | 78/2000 too-strict |
| W1 | 20 | 179/2000 too-generous | 242/2000 too-generous | 78/2000 too-strict | 213/2000 too-generous | 83/2000 holds |
| W1 | 29 | 163/2000 too-generous | 335/2000 too-generous | 77/2000 too-strict | 236/2000 too-generous | 90/2000 holds |
| W1 | 29r | 166/2000 too-generous | 322/2000 too-generous | 86/2000 holds | 247/2000 too-generous | 92/2000 holds |

## Rf nominal and honest

The find rule does not read the honest share. It is printed so the nominal cut can be set beside a cut that holds 5%.

### W0, one in ten

| Size | Nominal at .05 | Honest share | Cut |
| --- | --- | --- | --- |
| 7 | 141/1000 | 120/1000 | 0.039801 |
| 10 | 195/1000 | 195/1000 | 0.049751 |
| 14 | 248/1000 | 248/1000 | 0.049751 |
| 20 | 344/1000 | 313/1000 | 0.039801 |
| 29 | 452/1000 | 412/1000 | 0.039801 |
| 29r | 466/1000 | 409/1000 | 0.039801 |

### W1, one in ten

| Size | Nominal at .05 | Honest share | Cut |
| --- | --- | --- | --- |
| 7 | 291/1000 | 291/1000 | 0.049751 |
| 10 | 408/1000 | 408/1000 | 0.049751 |
| 14 | 540/1000 | 540/1000 | 0.049751 |
| 20 | 686/1000 | 686/1000 | 0.049751 |
| 29 | 815/1000 | 815/1000 | 0.049751 |
| 29r | 819/1000 | 819/1000 | 0.049751 |

### W0, one in five

| Size | Nominal at .05 | Honest share | Cut |
| --- | --- | --- | --- |
| 7 | 384/1000 | 345/1000 | 0.039801 |
| 10 | 479/1000 | 479/1000 | 0.049751 |
| 14 | 662/1000 | 662/1000 | 0.049751 |
| 20 | 822/1000 | 791/1000 | 0.039801 |
| 29 | 944/1000 | 931/1000 | 0.039801 |
| 29r | 920/1000 | 905/1000 | 0.039801 |

### W1, one in five

| Size | Nominal at .05 | Honest share | Cut |
| --- | --- | --- | --- |
| 7 | 683/1000 | 683/1000 | 0.049751 |
| 10 | 830/1000 | 830/1000 | 0.049751 |
| 14 | 940/1000 | 940/1000 | 0.049751 |
| 20 | 980/1000 | 980/1000 | 0.049751 |
| 29 | 1000/1000 | 1000/1000 | 0.049751 |
| 29r | 999/1000 | 999/1000 | 0.049751 |

### W0, one in two

| Size | Nominal at .05 | Honest share | Cut |
| --- | --- | --- | --- |
| 7 | 839/1000 | 818/1000 | 0.039801 |
| 10 | 956/1000 | 956/1000 | 0.049751 |
| 14 | 991/1000 | 991/1000 | 0.049751 |
| 20 | 1000/1000 | 1000/1000 | 0.039801 |
| 29 | 1000/1000 | 1000/1000 | 0.039801 |
| 29r | 1000/1000 | 1000/1000 | 0.039801 |

### W1, one in two

| Size | Nominal at .05 | Honest share | Cut |
| --- | --- | --- | --- |
| 7 | 994/1000 | 994/1000 | 0.049751 |
| 10 | 999/1000 | 999/1000 | 0.049751 |
| 14 | 1000/1000 | 1000/1000 | 0.049751 |
| 20 | 1000/1000 | 1000/1000 | 0.049751 |
| 29 | 1000/1000 | 1000/1000 | 0.049751 |
| 29r | 1000/1000 | 1000/1000 | 0.049751 |

## Printed beside, not read

Tn, In, Zt and Mp. Nominal share at .05 and honest share, at each size, world and silence. Not read for the question.

| Silence | World | Size | Tn nominal | Tn honest | In nominal | In honest | Zt nominal | Zt honest | Mp nominal | Mp honest |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one in ten | W0 | 7 | 193/1000 | 169/1000 | 195/1000 | 179/1000 | 110/1000 | 140/1000 | 258/1000 | 179/1000 |
| one in ten | W0 | 10 | 243/1000 | 243/1000 | 251/1000 | 226/1000 | 189/1000 | 214/1000 | 337/1000 | 268/1000 |
| one in ten | W0 | 14 | 326/1000 | 294/1000 | 356/1000 | 314/1000 | 273/1000 | 300/1000 | 439/1000 | 325/1000 |
| one in ten | W0 | 20 | 422/1000 | 422/1000 | 433/1000 | 433/1000 | 381/1000 | 400/1000 | 569/1000 | 422/1000 |
| one in ten | W0 | 29 | 531/1000 | 469/1000 | 542/1000 | 510/1000 | 522/1000 | 543/1000 | 734/1000 | 577/1000 |
| one in ten | W0 | 29r | 531/1000 | 489/1000 | 534/1000 | 496/1000 | 500/1000 | 510/1000 | 701/1000 | 567/1000 |
| one in ten | W1 | 7 | 395/1000 | 288/1000 | 506/1000 | 372/1000 | 196/1000 | 227/1000 | 522/1000 | 308/1000 |
| one in ten | W1 | 10 | 529/1000 | 400/1000 | 688/1000 | 545/1000 | 296/1000 | 358/1000 | 684/1000 | 447/1000 |
| one in ten | W1 | 14 | 635/1000 | 496/1000 | 809/1000 | 553/1000 | 455/1000 | 492/1000 | 777/1000 | 578/1000 |
| one in ten | W1 | 20 | 761/1000 | 628/1000 | 906/1000 | 756/1000 | 618/1000 | 664/1000 | 893/1000 | 745/1000 |
| one in ten | W1 | 29 | 886/1000 | 802/1000 | 981/1000 | missing | 800/1000 | 817/1000 | 964/1000 | 881/1000 |
| one in ten | W1 | 29r | 866/1000 | 790/1000 | 967/1000 | 878/1000 | 789/1000 | 801/1000 | 947/1000 | 858/1000 |
| one in five | W0 | 7 | 465/1000 | 435/1000 | 513/1000 | 477/1000 | 318/1000 | 360/1000 | 661/1000 | 506/1000 |
| one in five | W0 | 10 | 567/1000 | 567/1000 | 589/1000 | 552/1000 | 463/1000 | 505/1000 | 754/1000 | 688/1000 |
| one in five | W0 | 14 | 736/1000 | 708/1000 | 764/1000 | 732/1000 | 682/1000 | 704/1000 | 904/1000 | 828/1000 |
| one in five | W0 | 20 | 863/1000 | 863/1000 | 872/1000 | 872/1000 | 813/1000 | 824/1000 | 964/1000 | 927/1000 |
| one in five | W0 | 29 | 954/1000 | 940/1000 | 951/1000 | 945/1000 | 936/1000 | 943/1000 | 996/1000 | 989/1000 |
| one in five | W0 | 29r | 941/1000 | 927/1000 | 939/1000 | 926/1000 | 915/1000 | 921/1000 | 995/1000 | 987/1000 |
| one in five | W1 | 7 | 791/1000 | 675/1000 | 866/1000 | 767/1000 | 478/1000 | 530/1000 | 903/1000 | 770/1000 |
| one in five | W1 | 10 | 886/1000 | 805/1000 | 942/1000 | 872/1000 | 705/1000 | 748/1000 | 965/1000 | 877/1000 |
| one in five | W1 | 14 | 965/1000 | 926/1000 | 981/1000 | 924/1000 | 900/1000 | 921/1000 | 992/1000 | 959/1000 |
| one in five | W1 | 20 | 996/1000 | 981/1000 | 999/1000 | 986/1000 | 974/1000 | 977/1000 | 1000/1000 | 991/1000 |
| one in five | W1 | 29 | 1000/1000 | 1000/1000 | 1000/1000 | missing | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |
| one in five | W1 | 29r | 999/1000 | 998/1000 | 1000/1000 | 998/1000 | 995/1000 | 995/1000 | 1000/1000 | 999/1000 |
| one in two | W0 | 7 | 891/1000 | 873/1000 | 907/1000 | 891/1000 | 665/1000 | 740/1000 | 985/1000 | 969/1000 |
| one in two | W0 | 10 | 971/1000 | 971/1000 | 971/1000 | 966/1000 | 905/1000 | 921/1000 | 998/1000 | 997/1000 |
| one in two | W0 | 14 | 988/1000 | 988/1000 | 992/1000 | 988/1000 | 988/1000 | 991/1000 | 1000/1000 | 1000/1000 |
| one in two | W0 | 20 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 997/1000 | 997/1000 | 1000/1000 | 1000/1000 |
| one in two | W0 | 29 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |
| one in two | W0 | 29r | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 998/1000 | 998/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 7 | 995/1000 | 987/1000 | 999/1000 | 995/1000 | 800/1000 | 844/1000 | 1000/1000 | 998/1000 |
| one in two | W1 | 10 | 999/1000 | 997/1000 | 999/1000 | 998/1000 | 978/1000 | 993/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 14 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 998/1000 | 998/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 20 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 29 | 1000/1000 | 1000/1000 | 1000/1000 | missing | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 29r | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |

## Predictions

Each line is one claim of the predictions in `plan.md`, paragraph by paragraph. Inside a paragraph a figure of the curve comes after the call it supports, so the order is not always the plan's, and a sentence with two claims is two lines. The headline is W0, one cue in five. One cue in ten follows. Then 29r on the headline, then the nulls, then W1 at one cue in five. One cue in two was not a prediction. A line that says about is cannot be told, because no band was stated.

11 right, 4 wrong, 10 cannot be told, 25 predictions.

| Prediction | Verdict | Numbers |
| --- | --- | --- |
| The nominal shares of Rf rise with size, so the ladder is in order. | right | W0, one cue in five: 384/1000, 479/1000, 662/1000, 822/1000, 944/1000, order=in |
| Sizes 7, 10 and 14 stay under 800 of 1,000. | right | W0, one cue in five: 384/1000, 479/1000, 662/1000 |
| Sizes 20 and 29 are at or above 800 of 1,000. | right | W0, one cue in five: 822/1000, 944/1000 |
| The smallest enough size is 20. | right | W0, one cue in five: smallest=20 |
| Both curves put the crossing between 14 and 20. | right | W0, one cue in five: 14 is 662/1000, 20 is 822/1000 |
| On the size-7 curve, size 20 is only a little above the bar, so this call can miss by one size. | cannot be told | W0, one cue in five: size 20 is 822/1000, smallest=20. No band was stated, and 'can miss' is not a claim that it misses. |
| The headline curve gives about 524, 677 and 832 of 1,000 at 10, 14 and 20. | cannot be told | about 524, 677, 832; came out 479/1000, 662/1000, 822/1000. No band was stated. |
| The size-7 curve gives about 512, 654 and 804 of 1,000 at 10, 14 and 20. | cannot be told | about 512, 654, 804; came out 479/1000, 662/1000, 822/1000. No band was stated. |
| The size-7 curve gives about 924 of 1,000 at 29 draws with replacement. | cannot be told | about 924; came out 920/1000 at 29r, W0, one cue in five. No band was stated. |
| Not by 29 in W0. | right | one cue in ten, W0: 452/1000 at 29, smallest=not-by-29 |
| Not by 29 in W1. | wrong | one cue in ten, W1: 815/1000 at 29, smallest=29 |
| Half the one-in-five shift, on the headline curve, is about 400 of 1,000 at 29 encounters in W0. | cannot be told | about 400; came out 452/1000. No band was stated. |
| 55% of that shift is about 470 of 1,000 at 29 encounters in W0. | cannot be told | about 470; came out 452/1000. No band was stated. |
| Half of the shift implied by the size-7 share is about 700 of 1,000 at size 29 in W1. | cannot be told | about 700; came out 815/1000. No band was stated. |
| 55% of that shift is about 780 of 1,000 at size 29 in W1. | cannot be told | about 780; came out 815/1000. No band was stated. |
| Both worlds stay under 800. | wrong | one cue in ten at 29: W0 452/1000, W1 815/1000 |
| W1 is the one that sits nearer the bar. | right | one cue in ten at 29: W1 815/1000 is 15 from 800, W0 452/1000 is 348 from 800 |
| Overlap of the 120 s windows makes one cue in ten a little more than half of one cue in five, not close to four fifths of it. | cannot be told | No distance was stated, and this run does not count how many windows overlap. At 29 the nominal shares are W0 452/1000 against 944/1000, and W1 815/1000 against 1000/1000. |
| On the headline, the 29r nominal share comes out lower than the size-29 share. | right | W0, one cue in five: 29r 920/1000, 29 944/1000 |
| The two 95% Wilson intervals overlap. | right | W0, one cue in five: 29 is 92.7976-95.6625, 29r is 90.1533-93.5252 |
| Rf stays usable at every size in both worlds, including 29r. | right | 12 nulls. W1, size 14, 78/2000, too-strict, which is usable |
| I expect every new null to hold. | wrong | new nulls: W0, size 10, 99/2000, holds; W0, size 14, 99/2000, holds; W0, size 20, 107/2000, holds; W0, size 29r, 103/2000, holds; W1, size 10, 93/2000, holds; W1, size 14, 78/2000, too-strict; W1, size 20, 83/2000, holds; W1, size 29r, 92/2000, holds |
| I do not expect too strict either. | wrong | new nulls: W1, size 14, 78/2000, too-strict |
| I expect the smallest enough size there to be 10. | right | W1, one cue in five: 7=683/1000 not-enough, 10=830/1000 enough, 14=940/1000 enough, 20=980/1000 enough, 29=1000/1000 enough, smallest=10 |
| The size-7 curve gives about 829 of 1,000 at 10 encounters. | cannot be told | W1, one cue in five: about 829; came out 830/1000. No band was stated. |
