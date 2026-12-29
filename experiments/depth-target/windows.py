"""Paired clocks at all breakpoints. Performed by: @weals-theater with OpenAI Codex."""
from dataclasses import dataclass
from inputs import nearest, same, M, STEP, BOUND

HALF_TICK = STEP//2
LEFT,RIGHT = -2*BOUND,2*BOUND


def covered(sensor,s,e):
    # Times here are half microseconds, while wear intervals are in microseconds.
    first,last = s-132*M,e+132*M
    if first<max(0,2*sensor.on) or last>=2*sensor.off:
        return False
    if last>2*(len(sensor.depth)-1)*STEP:
        return False
    a = nearest(first,2*STEP)
    b = nearest(last,2*STEP)
    return sensor.missing[a]==sensor.missing[b+1]


@dataclass(frozen=True)
class Window:
    line: int
    s: int
    e: int
    target: int
    wearer: int
    caller_change: int
    listener_change: int
    before: tuple
    after: tuple
    unguarded: tuple


@dataclass
class Cue:
    call: object
    caller: object
    listener: object
    clock: int
    direction: int
    duplicates: tuple

    def times(self,delta):
        q = 2*self.clock+self.direction*delta
        return 2*self.call.start+q,2*self.call.end+q

    def read(self,delta):
        s,e = self.times(delta)
        if any(abs(s-2*v)<=4*M for v in self.duplicates):
            return 'double credit',None
        if not covered(self.caller,2*self.call.start,2*self.call.end):
            return 'caller coverage',None
        if not covered(self.listener,s,e):
            return 'listener coverage',None
        c = self.caller.depth
        p = self.listener.depth
        a,b = nearest(self.call.start,STEP),nearest(self.call.end,STEP)
        u,v = nearest(s,2*STEP),nearest(e,2*STEP)
        target,wearer = int(c[b]),int(p[v])
        if min(target,wearer)<5000:
            return 'shallow',None
        if abs(target-wearer)<10000:
            return 'gap',None
        return 'eligible',Window(self.call.line,self.call.start,self.call.end,target,wearer,
                                 int(c[a-60]-c[a-360]),int(p[u-60]-p[u-360]),
                                 (int(p[u-660]),int(p[u-60])),(int(p[v+60]),int(p[v+660])),
                                 (int(p[u-600]),int(p[u]),int(p[v]),int(p[v+600])))

    def changes(self,positions=False):
        # Clock shifts enter all sensor accesses through the start or end phase.
        # All change points are integral microseconds. A half microsecond to
        # their right represents the following open interval.
        a = self.call.start+self.clock
        b = self.call.end+self.clock
        cuts = {0,-BOUND,BOUND}
        cuts.update(v-a+d for v in self.duplicates for d in (-2*M,2*M))
        cuts.add(max(self.listener.on,0)-a+66*M)
        cuts.add(self.listener.off-b-66*M)
        cuts.add((len(self.listener.depth)-1)*STEP-b-66*M)
        for t in (a,b):
            first = (t-BOUND-HALF_TICK)//STEP
            for k in range(first,first+2*BOUND//STEP+3):
                cuts.add(k*STEP+HALF_TICK-t)
        pivots = {2*x*self.direction for x in cuts if abs(x)<=BOUND}
        tests = pivots | {x+1 for x in pivots if x<RIGHT}
        active = ticks = None
        for delta in sorted(tests):
            val = self.read(delta)[1]
            sample = (tuple(nearest(x,2*STEP) for x in self.times(delta))
                      if val is not None and positions else None)
            if val!=active or sample!=ticks:
                yield delta,val
                active,ticks = val,sample


def groups(tags,offset):
    pair = []
    for order in range(2):
        ca,c = tags[order]
        cb,b = tags[1-order]
        sign = 1-2*order
        pair.append([Cue(x,c,b,sign*offset,sign,
                      tuple(y.start for y in cb if y.focal and same(x,y))) for x in ca if x.focal])
    return pair


def fixed(pair,delta=0):
    return tuple(tuple(w for cue in arm if (w:=cue.read(delta)[1]) is not None)
                 for arm in pair)


def sweep(pair,positions=False):
    active = [{},{}]
    changes = {LEFT:[],0:[],RIGHT:[]}
    for i,arm in enumerate(pair):
        for cue in arm:
            for delta,val in cue.changes(positions):
                changes.setdefault(delta,[]).append((i,cue.call.line,val))
    for delta in sorted(changes):
        for i,j,w in changes[delta]:
            if w is None:
                del active[i][j]
            else:
                active[i][j] = w
        yield delta,tuple(tuple(block[k] for k in sorted(block)) for block in active)


def disjoint(rows):
    end = None
    n = 0
    for w in sorted(rows,key=lambda a:(a.e,a.line)):
        if end is None or w.s-66*M>end:
            end = w.e+66*M
            n += 1
    return n
