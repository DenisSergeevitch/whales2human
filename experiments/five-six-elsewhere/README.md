# Fives and sixes elsewhere: replay

[Plan](plan.md) · [Trial on made-up worlds](control.txt)

Python 3.11 or newer, standard library only. Keep the two tables outside the checkout: `rsos211737_si_002.xlsx` from [figshare 19732274](https://doi.org/10.6084/m9.figshare.19732274.v1) and the analyzed codas `hvj6k.csv` from [OSF W39RM](https://osf.io/download/hvj6k/). The program stops if a checksum differs.

```sh
python3 -I experiments/five-six-elsewhere/five_six.py "$D/rsos211737_si_002.xlsx" "$D/hvj6k.csv" --count --control
python3 -I experiments/five-six-elsewhere/five_six.py "$D/rsos211737_si_002.xlsx" "$D/hvj6k.csv" --score
```

About one minute each.

Checks chosen after the score, and a second program written from the plan's text:

```sh
python3 -I experiments/five-six-elsewhere/checks.py "$D/rsos211737_si_002.xlsx" "$D/hvj6k.csv"
python3 -I experiments/five-six-elsewhere/check.py "$D/rsos211737_si_002.xlsx" "$D/hvj6k.csv"
```

The review: a third program written from the plan alone, then attacks chosen after the score (about 80 s). Parts 3 and 4 of the attacks reuse functions of the main program.

```sh
python3 -I experiments/five-six-elsewhere/review_check.py "$D/rsos211737_si_002.xlsx" "$D/hvj6k.csv"
python3 -I experiments/five-six-elsewhere/review_attacks.py "$D/rsos211737_si_002.xlsx" "$D/hvj6k.csv"
python3 -I experiments/five-six-elsewhere/kinds.py "$D/rsos211737_si_002.xlsx" "$D/hvj6k.csv"   # kinds.txt, two minutes
```

Expected: [result.txt](result.txt) with `VERDICT HELD` and link +0.530, [checks.txt](checks.txt), [check.txt](check.txt), [review_check.txt](review_check.txt), [review_attacks.txt](review_attacks.txt). Outputs repeat exactly with Python 3.14. Result page: [T-2603](../../theories/current/five-six-elsewhere.md). The group means derive from CC BY 4.0 (Vachon and others 2022) and CC BY-SA 4.0 (Hersh and others 2026) tables.
