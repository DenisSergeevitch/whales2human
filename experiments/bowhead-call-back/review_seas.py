"""Reviewer: true answers in made-up seas that also hold calls placed twice, or whales that repeat a call. The author's own seas and rule (bowheads.py).
  python3 -I review_seas.py KIND ..    about 3 min a kind"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bowheads as b
b.KINDS.update({'5% placed twice, answers 1.20':dict(doubles=.05,answers=.20),'2% placed twice':dict(doubles=.02),'2% placed twice, answers 1.15':dict(doubles=.02,answers=.15),'2% placed twice, answers 1.20':dict(doubles=.02,answers=.20),'runs every 20 s, answers 1.20':dict(gap=20.,gs=.35,runs=.15,wide=.08,answers=.20)})
for k in sys.argv[1:]: sys.argv = sys.argv[:1]; b.made_up(k, 2, 30, 7)
