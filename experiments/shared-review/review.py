"""Enumerate the complete schedule, both reviewer orders and redraw controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio
import info


def errors(table, truth):
    mask = slice(0, 3) if truth else slice(3, 6)
    return tuple(Q(int(cell.sum()), int(table.sum())) for cell in
                 (table[mask, :], table[:, mask], table[mask, mask]))


def risk(triple):
    a, b, j = triple
    return (a, b, j, j/a if a else None, (b-j)/(1-a) if a < 1 else None,
            j/b if b else None, (a-j)/(1-b) if b < 1 else None)


def mixture(block):
    return block[audio.WEAK] + 9*block[audio.LOUD]


def tests(blank, plant, ok):
    a, b = risk(errors(blank, 0)), risk(errors(plant, 1))
    cap = Q(1, 5)
    marginal = max(*a[:2], *b[:2]) <= cap
    failure = b[3] is not None and b[3] > cap
    return marginal, failure, marginal and failure and not ok


def fmt(values):
    return ' '.join('--' if x is None else f'{float(x):.6f}' for x in values)


def replay(mats, cross):
    print('219 clips x 32 phases = 7008 background/phase draws per strength')
    print('E = energy, T = template, error rates in [0,1], -- = no such history')
    print('level E T both T|E-wrong T|E-right E|T-wrong E|T-right'
          ' best++ best-- feasible')
    for s in range(2):
        for c in range(2):
            block = mats[s, c]
            blank, plant = block[0], mixture(block)
            print('saturation', bool(s), 'energy channel', c, 'template channel', 1-c)
            print('sham', fmt(risk(errors(blank, 0))))
            flags = [0, 0]
            for label, law in [('mix', plant)] + list(zip(audio.K[1:], block[1:])):
                caps, ok = info.criterion(info.laws(blank, law))
                print(label, fmt(risk(errors(law, 1))), fmt(caps), ok)
                status = tests(blank, law, ok)
                if label == 'mix':
                    print('mix: marginal pass, conditional miss > cap, joint forecast', status)
                else:
                    flags[0] += status[0]
                    flags[1] += status[2]
            print('single strengths: marginal pass and joint forecast counts', *flags)
            for truth, base in ((0, blank), (1, plant)):
                a, b, both = errors(base, truth)
                level = errors(cross[s, c] if truth else blank, truth)
                assert level[:2] == (a, b)
                scene = sum(
                    Q(w, 10)*errors(block[i], truth)[0]*errors(block[i], truth)[1]
                    for i, w in ((audio.WEAK, 1), (audio.LOUD, 9))) if truth else a*b
                for design, j in [('shared', both), ('redraw_level', level[2]),
                                  ('redraw_scene', scene), ('redraw_both', a*b)]:
                    print(truth, design, fmt(risk((a, b, j))))
            if not s and not c:
                for name, tab in [('sham', blank), ('weighted plant', plant)]:
                    print(name, 'histogram by counts 0..5 E rows, T columns')
                    for row in tab:
                        print(' '.join(map(str, row)))


if __name__ == '__main__':
    replay(*audio.collect(sys.argv[1]))
