"""Both answers counted again, from the words of the two plans and the tables alone.

    python3 recount.py          Python 3 with NumPy, about a second

Written by an agent (Claude Opus 5.6) that had seen neither the programs of the study nor what they print.
CHOICE marks the places where the words of a plan leave something open.
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DRAWS = 10_000
KINDS = 'calls', 'buzzes'


def table(name):
    with open(HERE / name, newline='', encoding='utf-8') as lines:
        return list(csv.DictReader(lines))


def is_steady(times):
    """Each of the last four gaps is longer than the one before. That takes five gaps, so six clicks."""
    gaps = np.diff(sorted(times)[-6:])
    return int(len(gaps) == 5 and all(gaps[1:] > gaps[:-1]))


# ------------------------------------------------------------------------------------------------ the first test

def first_test():
    print('1. THE FIRST TEST (plan.md)\n')
    ways = 'mean', 'neighbours'
    day = {r['id']: f"{r['station']} {r['date']}" for r in table('series.csv')}
    ends = {r['id']: r for r in table('read.csv')}
    steady = {i: int(r['steady']) for i, r in ends.items() if float(r['last_gap_in_paces']) >= 2.5}
    assert set(steady) == {i for i, r in ends.items() if r['finished'] == '1'}      # the table says the same
    days = sorted({day[i] for i in steady})
    print(f'{len(ends)} ends on {len({day[i] for i in ends})} days. Finished: {len(steady)} ({len(steady) / len(ends):.0%}) '
          f'on {len(days)} days, {sum(steady.values())} of these steady.')

    planted = [r for r in table('rulers.csv') if r['way'] in ways]
    for r in planted:
        r['counts'] = r['silent'] == '1' and float(r['open']) >= 0.8 and float(r['last_gap_in_paces']) >= 2.5
    # CHOICE: "at least half of the ends planted there" is taken over both ways of planting together.
    counting = {place: [np.mean([r['counts'] for r in planted if r['id'] == place and r['way'] in some])
                        for some in (ways, ways[:1], ways[1:])] for place in dict.fromkeys(r['id'] for r in planted)}
    used = {place for place, (both, *_) in counting.items() if both >= 0.5}
    print(f'Places where at least half of the planted ends count: {len(used)} of {len(counting)},',
          'the places of these ends.' if used == set(ends) else 'NOT the places of these ends.')
    for place, (both, *each) in counting.items():
        if min(each) < 0.5:
            print(f'  {place}: {both:.1%} of the planted ends count, {each[0]:.0%} and {each[1]:.0%} in the two ways, '
                  f'{"used" if place in used else "not used"}')

    # How often each day, date and whale comes up when they are drawn with repeats, 10,000 times.
    rng = np.random.default_rng(1)
    sources = {kind: sorted({r['source'] for r in planted if r['kind'] == kind}) for kind in KINDS}
    drawn = {name: rng.multinomial(len(things), np.full(len(things), 1 / len(things)), DRAWS)
             for name, things in (('days', days), *sources.items())}

    def ruler(way, kind, places_alike):
        """The share of steady ends, as it is and in every draw. Days without a counting end of a whale are left out."""
        cells = defaultdict(lambda: defaultdict(list))
        for r in planted:
            if r['counts'] and r['id'] in ends and (r['way'], r['kind']) == (way, kind) and day[r['id']] in days:
                cells[days.index(day[r['id']]), sources[kind].index(r['source'])][r['id']].append(int(r['steady']))
        share, there = np.zeros((2, len(days), len(sources[kind])))
        for cell, places in cells.items():
            there[cell] = 1
            share[cell] = np.mean([np.mean(p) for p in places.values()] if places_alike else sum(places.values(), []))
        in_draws = [((drawn['days'] @ x) * drawn[kind]).sum(1) for x in (share, there)]
        return share.sum() / there.sum(), in_draws[0] / in_draws[1]

    def of_real_ends(steady):
        by_day = np.array([np.mean([yes for i, yes in steady.items() if day[i] == d]) for d in days])
        return by_day.mean(), drawn['days'] @ by_day / len(days)

    def read(steady, rulers, show=False):
        answers = []
        share, in_draws = of_real_ends(steady)
        for way in ways:
            limits = {}
            for kind in KINDS:
                low, high = limits[kind] = np.percentile(in_draws - rulers[way, kind][1], [2.5, 97.5])
                if show:
                    print(f'  {way:10} {kind:6} ruler {rulers[way, kind][0]:.1%}, real minus ruler '
                          f'{100 * (share - rulers[way, kind][0]):+.1f} points ({100 * low:+.1f} to {100 * high:+.1f})')
            calls, buzzes = limits['calls'], limits['buzzes']
            answers.append('uneven' if calls[1] < 0 and buzzes[0] <= 0 <= buzzes[1] else
                           'steady' if calls[0] <= 0 <= calls[1] and buzzes[0] > 0 else 'open')
        if answers[0] != answers[1] or answers[0] == 'uneven' and len(steady) < 0.75 * len(ends):
            return 'open'
        return answers[0]

    share, in_draws = of_real_ends(steady)
    low, high = np.percentile(in_draws, [2.5, 97.5])
    print(f'\nSteady, days counted equally: {share:.1%} ({low:.1%} to {high:.1%})')
    # CHOICE: "first over the ends of a day for each date or whale" can mean that the planted ends of a day lie in one
    # pool (what the words say), or that each place of the day counts alike (what gives the table of the plan).
    for places_alike in (False, True):
        print('\nEach place of a day counts alike:' if places_alike else '\nAll planted ends of a day in one pool:')
        rulers = {(way, kind): ruler(way, kind, places_alike) for way in ways for kind in KINDS}
        answer = read(steady, rulers, show=True)
        print(f'  Reading: {answer.upper()}')
        for old in (1, 0):
            changed = [i for i in steady if steady[i] == old and read({**steady, i: 1 - old}, rulers) != answer]
            print(f'  {"Steady" if old else "Uneven"} ends that would change it if read the other way:',
                  f'{len(changed)} of {list(steady.values()).count(old)}', *changed)
    print('\nThe rule about the second program cannot be checked: its readings are not in these tables.')


# ----------------------------------------------------------------------------------------------- the second test

def second_test():
    print('\n\n2. THE SECOND TEST (second/plan.md)\n')
    ways = 'mean', 'neighbours', 'other', 'turned', 'drift'
    ends = {r['id']: r for r in table('second/ends.csv')}
    day = {i: f"{r['station']} {r['date']}" for i, r in ends.items()}
    foreign = {r['id']: int(r['most_often']) / int(r['planted']) for r in table('second/foreign.csv')}
    counts = defaultdict(list)
    for r in table('second/rulers.csv'):
        if int(r['counted']):
            counts[r['id'], r['way'], r['kind']].append({k: int(r[k]) for k in ('counted', 'steady', 'read_as_planted')})

    def share(place, kind, column='steady', ways=ways):
        """Dates or whales count equally, then the ways of planting. What has no counting end is left out."""
        return np.mean([np.mean([r[column] / r['counted'] for r in counts[place, way, kind]])
                        for way in ways if counts[place, way, kind]])

    def kept(place, kind, ways=ways):
        return min(max(share(place, kind, ways=ways), 0.1), 0.9)

    def plain(place, kind):
        """Every planted end counts equally."""
        lines = [r for way in ways for r in counts[place, way, kind]]
        return sum(r['read_as_planted'] for r in lines) / sum(r['counted'] for r in lines)

    # CHOICE: the shares of steady ends are averaged as "The score" says. "At least one in five is read exactly as
    # planted" is a plain count of ends: averaged like the shares it does not give the plan's column.
    signs = [i for i, r in ends.items() if r['read_before'] + r['middle'] + r['silence'] + r['agreement'] == '0111']
    apart = [i for i in signs if kept(i, 'calls') - kept(i, 'buzzes') >= 0.25]
    exact = {i: min(plain(i, kind) for kind in KINDS) for i in apart}
    exact_like_shares = {i: min(share(i, kind, 'read_as_planted') for kind in KINDS) for i in apart}
    places, same = [sorted(i for i in apart if e[i] >= 0.2 and foreign[i] <= 0.25) for e in (exact, exact_like_shares)]
    print(f'{len(signs)} new ends have the three signs. In {len(apart)} places the rulers lie 25 points apart. '
          f'{len(places)} places on {len({day[i] for i in places})} days keep all three rules.')
    print('Fallen out by "exactly as planted":', ', '.join(f'{i} {exact[i]:.1%}' for i in apart if exact[i] < 0.2))
    print('Fallen out by the foreign sound:', ', '.join(f'{i} {foreign[i]:.1%}' for i in apart if foreign[i] > 0.25))

    in_plan = {i: tuple(map(int, numbers)) for i, *numbers in re.findall(
        r'^\| (\w\d{3}) \|[^|]*\| (\d+)% \| (\d+)% \| (\d+)% \|$', (HERE / 'second/plan.md').read_text('utf-8'), re.M)}
    differs = set(in_plan) ^ set(places)
    print('\nend   day                          calls  buzzes   exactly as planted (averaged like the shares)   foreign')
    for i in places:
        row = share(i, 'calls'), share(i, 'buzzes'), exact[i]
        print(f'{i}  {day[i]:28} {row[0]:5.1%} {row[1]:7.1%} {row[2]:20.2%} {exact_like_shares[i]:22.1%} '
              f'{foreign[i]:15.1%}')
        if tuple(round(100 * x) for x in row) != in_plan.get(i):
            differs.add(i)
    print('Differs from the table of the plan:', ', '.join(sorted(differs)) or 'nothing')
    print('The same places with the other average:', 'yes' if same == places else 'no')

    labels = sorted(table('second/new-labels.csv'), key=lambda r: float(r['time_in_piece_s']))

    def is_named(r):
        return {r['eyes_1'], r['eyes_2']} in ({'own'}, {'own', 'unsure'})

    def clicks_of_the_eyes(place):
        times = []
        for r in labels:
            if r['id'] == place and r['planted'] == '' and is_named(r):
                if not times or float(r['time_in_piece_s']) - times[-1] > 0.009:
                    times.append(float(r['time_in_piece_s']))
        return times

    read = {r['id']: r for r in table('second/read.csv')}
    program = {i: int(read[i]['steady']) for i in places if read[i]['finished'] == '1'}
    clicks = {i: clicks_of_the_eyes(i) for i in program}
    eyes = {i: is_steady(clicks[i]) for i in program if len(clicks[i]) >= 6}

    def odds(steady, ways=ways):
        """How many to 1 for the buzzes."""
        value = 1
        for i, yes in steady.items():
            calls, buzzes = kept(i, 'calls', ways), kept(i, 'buzzes', ways)
            value *= buzzes / calls if yes else (1 - buzzes) / (1 - calls)
        return value

    def answer(program, eyes):
        side = 'uneven' if odds(program) >= 10 else 'steady' if odds(program) <= 0.1 else 'open'
        eyes_agree = odds(eyes) > 1 if side == 'uneven' else odds(eyes) < 1
        enough = len(program) >= 0.75 * len(places) and len(program) - len(eyes) <= 0.25 * len(program)
        return side if eyes_agree and enough else 'open'

    print(f'\n{len(program)} of {len(places)} ends are finished, not', *[i for i in places if i not in program])
    print('Expected steady ends:', ', '.join(f'{sum(kept(i, kind) for i in program):.1f} like the {kind}' for kind in KINDS))
    for name, steady in (('program', program), ('eyes', eyes)):
        print(f'By the {name:7} {sum(steady.values())} of {len(steady)} are steady, {odds(steady):.1f} to 1 for the buzzes:',
              *[i for i in steady if steady[i]])
    print('The eyes name at least', min(map(len, clicks.values())), 'clicks in each of these ends')
    print('Answer by all rules:', answer(program, eyes).upper())

    print('\nReported only')
    old_days = {day[i] for i, r in ends.items() if r['read_before'] == '1'}
    for name, group in (('without', [i for i in program if day[i] not in old_days]),
                        ('with', [i for i in program if day[i] in old_days])):
        by_program, by_eyes = [{i: reader[i] for i in group if i in reader} for reader in (program, eyes)]
        print(f'  Days {name} an end of the first test: {sum(by_program.values())} of {len(group)} steady, '
              f'{odds(by_program):.1f} to 1 for the buzzes (eyes {odds(by_eyes):.1f})')
    for name, some in (('Own', ways[:2]), ('Changed', ways[2:])):
        print(f'  {name} voice alone: {odds(program, some):.1f} to 1 (eyes {odds(eyes, some):.1f})')
    print('  At least half read exactly as planted:', *[i for i in places if exact[i] >= 0.5])
    print('  Planted clicks that the eyes name:', sum(is_named(r) for r in labels if r['truth'] == '1'),
          'of', sum(r['truth'] == '1' for r in labels))
    for name, reader in (('program', program), ('eyes', eyes)):
        print(f'\nOne end of the {name} read the other way: odds for the buzzes and answer')
        for i in reader:
            other = {**reader, i: 1 - reader[i]}
            new = answer(other, eyes) if reader is program else answer(program, other)
            print(f'  {i}  {"steady to uneven" if reader[i] else "uneven to steady"} {odds(other):7.1f}  {new}')


# ----------------------------------------------------------------------------------------------- the click times

def click_times():
    print('\n\n3. DOES "STEADY" FOLLOW FROM THE CLICK TIMES (second/last-clicks.csv)?\n')
    times = defaultdict(list)
    for r in table('second/last-clicks.csv'):
        if r['whose'] == 'program' and r['planted'] == '':
            times[r['id']].append(float(r['time_in_piece_s']))
    for name in ('second/read.csv', 'second/again.csv'):
        ends = table(name)
        wrong = [r['id'] for r in ends if is_steady(times[r['id']]) != int(r['steady'])]
        print(f'{name}: yes in {len(ends) - len(wrong)} of {len(ends)} ends', *wrong and ['but not in', *wrong])
        for r in ends:
            gaps = 1000 * np.diff(times[r['id']])[-5:]
            smallest = min(np.diff(gaps))
            if abs(smallest) < 1.2:         # what the plan still calls "exactly as planted"
                print(f'  {r["id"]} is {"steady" if smallest > 0 else "uneven"} by {abs(smallest):.1f} ms. '
                      'Its last gaps in ms:', *[f'{g:.1f}' for g in gaps])


if __name__ == '__main__':
    first_test()
    second_test()
    click_times()
