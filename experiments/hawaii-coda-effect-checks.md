# T-1415 recorded outputs

[Plan](hawaii-coda-effect-plan.md) · [Result](../theories/current/hawaii-coda-effect.md). Changes are in log median interval, positive when slower.

## Held-out dates: gate, run before scoring

Codas are moved by minutes here, so nothing compares a coda with another whale at the same moment.

```
date, codas, bouts, tracks, expected bouts and pairs with a second whale (codas moved)
2017-07-14     0    0     0    0.0    0.0
2017-07-15    18    6    18    0.1    0.1
2017-07-22    29    3     7    0.0    0.0
2017-07-23     1    1    21    0.0    0.0
2017-07-24     1    1    20    0.0    0.0
2017-08-11     0    0     1    0.0    0.0
2017-08-17     0    0     1    0.0    0.0
2017-08-19    18    5     9    0.0    0.0
2017-08-20     6    1     2    0.0    0.0
2017-08-21     0    0     1    0.0    0.0
2017-08-23     0    0     0    0.0    0.0
2017-08-24     0    0     0    0.0    0.0
2017-09-04    86   41   595    3.5    3.8
2017-09-17     2    2     5    0.0    0.0
2017-09-19    21   14     7    0.0    0.0
2017-09-27     0    0     1    0.0    0.0
2017-09-28     0    0     4    0.0    0.0
2017-10-02    12   10    22    0.7    0.7
2017-10-22     2    2     4    0.0    0.0
2017-10-25     9    9     9    0.1    0.1
2017-11-06     5    5     3    0.0    0.0
2017-11-07    13   13     1    0.0    0.0
2017-11-18     2    2     0    0.0    0.0
2017-11-21    37   24    10    0.0    0.0
2017-11-26     3    2    14    0.1    0.1
2017-12-01     1    1     3    0.0    0.0
all: 4.5 bouts, 4.8 pairs; SD of the pooled change 0.0533
```

## Held-out dates: scored once

```
after a coda: 2 bouts, 2 pairs, 2 dates; change +0.0153 (95% -0.7785 to +0.8091), p 0.7270, SD of moves 0.0533
   2017-09-04 -0.047 (1), 2017-10-02 +0.078 (1)
before a coda: 5 bouts, 5 pairs, 2 dates; change +0.0904 (95% -0.7521 to +0.9330), p 0.0620, SD of moves 0.0488
   2017-09-04 +0.117 (4), 2017-10-02 -0.016 (1)
after ordinary clicks: 2 bouts, 3 pairs, 1 dates; change +0.1134 (95% -0.7401 to +0.9669), p 0.1000, SD of moves 0.0672
after a burst: 3 bouts, 3 pairs, 2 dates; change +0.0897 (95% -1.3184 to +1.4978), p 0.1410, SD of moves 0.0617
READING: too few cases
```

Second scorer, last two lines (its counts per detection are in the [list of detections](hawaii-coda-effect-detections.csv)):

```
after a coda: 2 bouts, 2 pairs, 2 dates, change +0.0165, p 0.7050, SD of moves 0.0524
before a coda: 5 bouts, 5 pairs, 2 dates, change +0.0901, p 0.0600, SD of moves 0.0486
```

## Development dates (exploratory)

```
after a coda: 77 bouts, 152 pairs, 4 dates; change -0.0019 (95% -0.0307 to +0.0268), p 0.8410, SD of moves 0.0090
   2017-07-16 +0.010 (21), 2017-07-31 -0.014 (7), 2017-09-18 -0.002 (19), 2017-10-28 -0.008 (30)
before a coda: 76 bouts, 147 pairs, 4 dates; change -0.0129 (95% -0.0408 to +0.0149), p 0.1420, SD of moves 0.0088
   2017-07-16 -0.021 (22), 2017-07-31 -0.008 (10), 2017-09-18 -0.006 (14), 2017-10-28 -0.012 (30)
after ordinary clicks: 294 bouts, 528 pairs, 4 dates; change -0.0124 (95% -0.0264 to +0.0015), p 0.0020, SD of moves 0.0044
after a burst: 42 bouts, 81 pairs, 4 dates; change -0.0033 (95% -0.0412 to +0.0346), p 0.7720, SD of moves 0.0119
READING: too few cases
added recordings: 230 bouts, change +0.0109, p 0.0680, SD of moves 0.0061
```

Second scorer:

```
2017-07-16: 71 codas, 25 bouts, 809 tracks
2017-07-31: 133 codas, 49 bouts, 686 tracks
2017-09-18: 206 codas, 63 bouts, 1082 tracks
2017-10-28: 168 codas, 59 bouts, 2324 tracks
after a coda: 77 bouts, 152 pairs, 4 dates, change -0.0018, p 0.8400, SD of moves 0.0091
before a coda: 76 bouts, 147 pairs, 4 dates, change -0.0131, p 0.1360, SD of moves 0.0089
```

Planted changes, floors of the reading ignored:

```
date, codas, bouts, tracks, expected bouts and pairs with a second whale (codas moved)
2017-07-16    71   25   809   17.5   37.5
2017-07-31   133   49   686    7.2   13.2
2017-09-18   206   63  1082   18.1   33.0
2017-10-28   168   59  2324   33.0   62.8
all: 75.9 bouts, 146.6 pairs; SD of the pooled change 0.0090
  change 0.00: at most 4% 62%, undetermined 38%
  change 0.02: at most 4% 12%, changes after a coda 14%, undetermined 74%
  change 0.03: at most 4% 0%, changes after a coda 45%, undetermined 55%
  change 0.04: changes after a coda 76%, undetermined 24%
  change 0.05: changes after a coda 92%, undetermined 8%
  change 0.07: changes after a coda 98%, undetermined 2%
  change 0.10: changes after a coda 100%
```

## Post hoc: by encounter, held-out

```
37 tables, 24 encounters; every 'date' below is an encounter
date, codas, bouts, tracks, expected bouts and pairs with a second whale (codas moved)
1705-175     0    0     1    0.0    0.0
1705-181     0    0     4    0.0    0.0
1705-196    12   10    22    0.7    0.7
1705-235     2    2     4    0.0    0.0
1705-246     9    9     9    0.1    0.1
1705-304    18   18     4    0.0    0.0
1705-337     2    2     0    0.0    0.0
1705-352    37   24    10    0.0    0.0
1705-392     3    2    14    0.1    0.1
1705-420     1    1     3    0.0    0.0
1705-97    86   41   595    3.5    3.7
1706-140     0    0     1    0.0    0.0
1706-162     0    0     1    0.0    0.0
1706-168    18    5     9    0.0    0.0
1706-172     0    0     1    0.0    0.0
1706-174     6    1     1    0.0    0.0
1706-176     0    0     1    0.0    0.0
1706-187     0    0     0    0.0    0.0
1706-271     2    2     5    0.0    0.0
1706-35     0    0     0    0.0    0.0
1706-39     6    4    13    0.1    0.1
1706-77    29    3     7    0.0    0.0
1706-79     1    1    21    0.0    0.0
1706-83     1    1    20    0.0    0.0
all: 4.4 bouts, 4.7 pairs; SD of the pooled change 0.0517
after a coda: 2 bouts, 2 pairs, 2 dates; change +0.0183 (95% -0.8138 to +0.8504), p 0.6950, SD of moves 0.0517
   1705-196 +0.084 (1), 1705-97 -0.047 (1)
before a coda: 5 bouts, 5 pairs, 2 dates; change +0.0883 (95% -0.7715 to +0.9481), p 0.0660, SD of moves 0.0488
   1705-196 -0.020 (1), 1705-97 +0.115 (4)
after ordinary clicks: 2 bouts, 3 pairs, 1 dates; change +0.1076 (95% -0.7108 to +0.9261), p 0.0860, SD of moves 0.0644
after a burst: 3 bouts, 3 pairs, 2 dates; change +0.0908 (95% -1.2571 to +1.4388), p 0.1400, SD of moves 0.0625
READING: too few cases
```

Second scorer:

```
after a coda: 2 bouts, 2 pairs, 2 dates, change +0.0137, p 0.7580, SD of moves 0.0553
before a coda: 5 bouts, 5 pairs, 2 dates, change +0.0909, p 0.0550, SD of moves 0.0464
```

## Post hoc: ordinary clicks and bursts with the quiet rule of the codas

Held-out encounters:

```
37 tables, 24 encounters; every 'date' below is an encounter
after a coda: 2 bouts, 2 pairs, 2 dates; change +0.0183 (95% -0.8138 to +0.8504), p 0.6950, SD of moves 0.0517
   1705-196 +0.084 (1), 1705-97 -0.047 (1)
before a coda: 5 bouts, 5 pairs, 2 dates; change +0.0883 (95% -0.7715 to +0.9481), p 0.0660, SD of moves 0.0488
   1705-196 -0.020 (1), 1705-97 +0.115 (4)
after ordinary clicks: 2 bouts, 3 pairs, 1 dates; change +0.1084 (95% -0.8110 to +1.0278), p 0.1050, SD of moves 0.0724
after a burst: 2 bouts, 2 pairs, 2 dates; change +0.0918 (95% -1.7178 to +1.9013), p 0.1670, SD of moves 0.0694
READING: too few cases
```

Development dates:

```
after a coda: 77 bouts, 152 pairs, 4 dates; change -0.0019 (95% -0.0307 to +0.0268), p 0.8410, SD of moves 0.0090
   2017-07-16 +0.010 (21), 2017-07-31 -0.014 (7), 2017-09-18 -0.002 (19), 2017-10-28 -0.008 (30)
before a coda: 76 bouts, 147 pairs, 4 dates; change -0.0129 (95% -0.0408 to +0.0149), p 0.1420, SD of moves 0.0088
   2017-07-16 -0.021 (22), 2017-07-31 -0.008 (10), 2017-09-18 -0.006 (14), 2017-10-28 -0.012 (30)
after ordinary clicks: 101 bouts, 173 pairs, 4 dates; change -0.0194 (95% -0.0433 to +0.0046), p 0.0140, SD of moves 0.0075
after a burst: 39 bouts, 73 pairs, 4 dates; change -0.0038 (95% -0.0439 to +0.0362), p 0.7490, SD of moves 0.0125
READING: too few cases
```

## Post hoc: 18 and 19 July, development

Detections 58, 60, 62 and 63 only (143 minutes), tables made the same way and not committed. No bout has a second whale, in place or moved.

```
date, codas, bouts, tracks, expected bouts and pairs with a second whale (codas moved)
2017-07-18     4    3     3    0.0    0.0
2017-07-19   461   30   170    0.0    0.0
```
