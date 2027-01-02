"""Draw the synthetic attached.json example. No external graphics library."""
import json
import sys
from fractions import Fraction as F
from math import hypot
from pathlib import Path

from sample import selected
from verify import Tracks


def draw(directory):
    sample, _ = selected(directory)
    track = Tracks(sample, json.loads(Path(__file__).with_name('attached.json').read_text()))
    origin = sample.marks[139][0][0]

    def position(sec):
        t = origin+1000*F(str(sec))
        return [float(b-a)/1000 for a, b in zip(track.at(t, 0), track.at(t, 1))]

    fig = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="358" viewBox="0 0 960 358">',
           '<title>One possible motion with a constant 3.231044 metre displacement</title>',
           '<desc>Tag b passes the source, turns and remains four metres or more from tag a.</desc>',
           '<rect width="960" height="358" fill="white"/>',
           '<g font-family="sans-serif" font-size="14" fill="#172F40">']

    teal, red, blue, gray = '#007368', '#B83F17', '#234D82', '#62778C'

    def label(x, y, content, color=gray, anchor='middle', size=14):
        fig.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'fill="{color}">{content}</text>')

    def line(points, color, width=1, dash='none'):
        seq = ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)
        fig.append(f'<polyline points="{seq}" fill="none" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def dot(x, y, color):
        fig.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" '
                   f'fill="{color}" stroke="white" stroke-width="1.5"/>')

    def view(t):
        x, y, _ = position(t)
        return 132+21*x, 220-21*y

    def graph(t):
        return 700+36*t, 298-13.5*hypot(*position(t))

    label(25, 31, 'Horizontal position relative to tag a', blue, 'start', 19)
    label(25, 55, 'First 3.6 seconds after the mark on 2186', gray, 'start')
    line([(472, 20), (472, 342)], '#D7DFE6')
    line([(35, 220), (450, 220)], '#C6D4DF')
    line([(132, 72), (132, 310)], '#C6D4DF')
    fig.append('<circle cx="132" cy="220" r="84" fill="none" stroke="#95A7B9" stroke-dasharray="5 4"/>')
    line([(132, 220), (132+21*float(track.d/1000), 220)], red, 2)
    dot(132, 220, blue)
    dot(132+21*float(track.d/1000), 220, red)
    label(120, 239, 'Tag a', blue, 'end')
    label(219, 239, 'Source', red, 'start')
    line([view(i/20) for i in range(73)], teal, 3)
    for time in (0, 1, 2, 3.6):
        dot(*view(time), teal)
    label(421, 278, 'Tag b at 0 s', teal, 'end')
    label(312, 203, '+1 s', teal)
    label(197, 135, '+2 s', teal)
    label(83, 87, '+3.6 s', teal, 'end')
    label(25, 336, 'Dashed circle at 4 m. Axes keep a fixed direction.', gray, 'start')

    label(501, 31, 'Distance between the two tags', blue, 'start', 19)
    label(501, 55, 'Three dimensions, metres', gray, 'start')
    for r in (0, 4, 8, 12, 16):
        y = 298-13.5*r
        line([(520, y), (916, y)], '#DCE5EC' if r != 4 else red, 1, 'none' if r != 4 else '5 4')
        label(510, y+5, r, gray if r != 4 else red, 'end')
    for t in (-4, -2, 0, 2, 4, 6):
        label(700+36*t, 317, str(t).replace('-', '−'))
    label(718, 342, 'Seconds from the tag-a mark on 2186')
    line([graph(i/20) for i in range(-100, 121)], teal, 3)
    for index, dx, dy in ((138, -20, -12), (139, 23, -9), (140, 21, -9), (143, 0, 24)):
        pair = sample.marks[index][0]
        x, y = graph((pair[0]-origin)/1000)
        dot(x, y, teal)
        label(round(x+dx), round(y+dy), pair[1], blue)
    return '\n'.join(fig+['</g>', '</svg>'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(draw(sys.argv[1]))
