"""Artificial arrays with controlled emissions, no field records."""
from itertools import product
from math import dist
from directions import SETTINGS, evaluate


# Deliberately artificial rectangular dimensions in mm.
RECEIVERS = [(0,0,5000),(30000,0,5000),(-30000,0,5000),(0,600000,5000)]
LEFT = (-2000000,0,100000)
RIGHT = (2000000,0,100000)


def simulate(first,second,delay,mask=0,speed=14691):
    values = []
    for row,(source,time) in enumerate(((first,0),(second,delay))):
        arrivals = []
        for j,(x,y,z) in enumerate(RECEIVERS):
            if mask & (1<<(4*row+j)):
                z = -z
            arrivals.append(time+round(10000*dist(source,(x,y,z))/speed))
        values.append(arrivals)
    return values


def examples():
    motion = [0]*4
    causes = ((LEFT,LEFT,25000), ((0,0,100000),(146910,0,100000),100000),
              (LEFT,RIGHT,3000000))
    n = 0
    for first,second,delay in causes:
        for mask in range(256):
            stamps = simulate(first,second,delay,mask)
            result,_ = evaluate(RECEIVERS,motion,stamps,SETTINGS['surface'])
            assert result[0]=='open'
            n+=1
        for key in ('direct','slow','fast','wide','interval'):
            setting = SETTINGS[key]
            if setting.high<14691 and delay==100000:
                continue
            stamps = simulate(first,second,delay,speed=setting.high)
            result,_ = evaluate(RECEIVERS,motion,stamps,setting)
            assert result[0]=='open'
            n+=1
    opposite,_ = evaluate(RECEIVERS,motion,simulate(LEFT,RIGHT,0),SETTINGS['direct'])
    assert opposite==('order','order')
    common = simulate(LEFT,RIGHT,70000)
    result,strict = evaluate(RECEIVERS,motion,common,SETTINGS['direct'])
    assert strict and result[0].startswith('direction-') and result[1]=='order'
    print('Artificial causal examples retained',n,'opposite and common order exclusions passed')
