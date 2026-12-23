"""#953: compare the two open cases with the plotting scale on TNO pp. 41–47."""
from argparse import ArgumentParser
from datetime import datetime, timedelta, timezone
from hashlib import file_digest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overdue_clock import events, near, lower, OPEN, SOUND
from overdue_travel import S, clicks, positions

PIN = "1a3e36322a4ab6c0104925e7a4bc829a7347bf060e8b95fb05a7310462c50889"
# Manual check of each upper panel in Fig. 3.16, CEE01 to CEE07.
# Rightmost labeled tick at the right border. These are not measured peaks.
RIGHT_EDGES = (1495, 1495, 1495, 1495, 1495, 1495, 1495)
# Table 3.9, CEE03. First XBT and last CTD, UTC.
FIRST = datetime(2017, 7, 1, 22, 42, 6, tzinfo=timezone.utc)
LAST = datetime(2017, 7, 2, 9, 15, 0, tzinfo=timezone.utc)


def main(root):
    with (root/"S101T/TNO-2018-R10958.pdf").open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PIN:
            raise ValueError("unexpected report")
    print("Manual inputs to check", RIGHT_EDGES, FIRST, LAST)
    cases = [c for c in events(clicks(root)) if c.key in OPEN]
    anchors = near(positions(root), cases)
    axis = max(RIGHT_EDGES)
    midnight = datetime(2017, 7, 1, tzinfo=timezone.utc)
    for c in cases:
        r = c.relative(c.reply)
        dt = (c.reply-c.emit)/S
        # Undo the conversion of a chord lower bound to seconds.
        distance = SOUND*(lower(c, anchors, r)+dt)
        travel = dt+2
        print("B", c.key, "minimum required speed", distance/travel)
        for label, ns in (("listed emission", c.emit), ("return", c.reply)):
            when = midnight+timedelta(seconds=ns/S)
            print(label, when.isoformat(timespec="milliseconds"),
                  "seconds before first cast", (FIRST-when).total_seconds())
        for speed in (axis, axis+10, axis+25, axis+50, 1500, 1600):
            deficit = distance-speed*travel
            print(speed, "m/s, signed deficit m", round(deficit, 3),
                  "extra error needed per end m", round(max(0., deficit/2), 3))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
