"""T-4547. Independent path summation for a specified sequence of hidden marks.

Track current role and all answer flags. The final transition to the
right endpoint emits its label but cannot itself set a search flag.
"""
from fractions import Fraction as F


def eliminate(system):
    size = len(system)
    for i in range(size):
        lead = system[i][i]
        assert lead
        for j in range(i,len(system[i])):
            system[i][j] /= lead
        for j in range(size):
            coeff = system[j][i]
            if j != i and coeff:
                system[j] = [x-coeff*y for x,y in zip(system[j],system[i])]
    return [row[size:] for row in system]


def answers(model, searches, word):
    f,(d0,d1),a,c,b = (model.f,model.d,model.natural,model.planted,model.b)
    size = 2 << len(searches)
    roles = (0,1)
    masks = range(size//2)
    d = d0,d1
    change = [f[i][1-i]+d0[i][1-i]+d1[i][1-i] for i in roles]
    left = [[sum(change[1-i]*d[x][i][j] for i in roles) for j in roles] for x in roles]
    total = sum(sum(row) for row in left)

    def draws(rates):
        weights = [F(1)]
        for p in rates:
            weights = [x*(1-p) for x in weights] + [x*p for x in weights]
        return list(enumerate(weights))

    def trials(response,i,j):
        return draws(response[k][i][j] for k in searches)

    # At the last stage either retain an endpoint or keep searching.
    # Earlier stages must eventually see the required hidden symbol.
    following = None
    for x in (None, *reversed(word)):
        system = [[F(u==v) for v in range(2*size)] for u in range(size)]
        for i in roles:
            for j in roles:
                blind = model.blind[i][j]
                missing = trials(a,i,j)
                planted = trials(c,i,j)
                for mask in masks:
                    row = system[2*mask+i]
                    row[2*mask+j] -= blind
                    for found,p in missing:
                        row[2*(mask|found)+j] -= (f[i][j]-blind)*p
                    if x is None:
                        for y in roles:
                            row[size+2*mask+y] += d[y][i][j]
                    else:
                        for found,p in planted:
                            continuation = following[2*(mask|found)+j]
                            rate = d[x][i][j]*p
                            for v,value in enumerate(continuation):
                                row[size+v] += rate*value
        following = eliminate(system)

    alarms = draws(1-1/b[k] for k in searches)
    def prob(x,y,mask):
        return sum(left[x][i]*p*following[2*m+i][2*mask+y]
                   for i in roles for m,p in alarms)/total
    return {mask:tuple(tuple(prob(x,y,mask) for y in roles) for x in roles)
            for mask in masks}
