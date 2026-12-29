"""Which tag windows, in the same order as the pinned clock table?"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import second
from second import np, score


def main(args, archive):
    _, bursts = second.intervals(archive, list(second.pairs(args.clock).values())[6])
    pool = score.build(args)
    data = score.sample(pool)[0]
    for shift in (0, -.25, .25):
        counts = np.zeros((2, 2, 2), int)
        for v in data:
            if v.day != 7 or not v.exposure:
                continue
            order = (1-v.direction, v.direction)
            for j, (marks, t) in zip(order, second.tag_windows(pool, v), strict=True):
                fast = second.raw_occupancy(marks, t)[2]
                spans = bursts[j] + shift - t/second.T
                overlap = np.clip(np.minimum(3, spans[:, 1])
                                  - np.maximum(0, spans[:, 0]), 0, None).sum()
                counts[j, int(fast), int(overlap > 1e-6)] += 1
        assert np.all(counts.sum((1, 2)) == 47)
        print('shift', shift, 'counts', counts.tolist())


if __name__ == '__main__':
    archive = Path(sys.argv.pop(1))
    main(score.parse(), archive)
