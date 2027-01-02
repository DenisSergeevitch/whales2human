"""Printed anchors only. Times are minutes from midnight of the start day."""
from itertools import product
from pathlib import Path
import hashlib
import sys

# Fig, first and last labelled columns, first hour, hours between ticks
# at those two columns, on/off columns, GMT start/end strings, stated minutes.
ROWS = [
 (12,197,1361,15,16,214,1358,'19:15','32:54',945),
 (13,196,1378,10,40,212,1367,'16:58','55:43',2325),
 (14,201,1415,9,4,241,1358,'12:56','16:37',220),
 (15,195,1377,11,17,229,1355,'17:10','33:21',971),
 (16,195,1377,9,11,313,1337,'15:18','24:49',571),
]


def minutes(t):
    hour,minute=map(int,t.split(':'))
    return 60*hour+minute


def compare(row, changes=(0,)*6):
    n,left,right,h,span,on,off,begin,end,stated=row
    a,b,c,d,e,f=changes
    def locate(x):
        return 60*(h+span*(x-left-a)/(right+b-left-a))
    x,y=locate(on+c),locate(off+d)
    start,stop=minutes(begin)+e,minutes(end)+f
    return (stop-start, stated, y-x, start-x,stop-y,(y-x)-(stop-start))


def corners(row,px):
    return [compare(row, v) for v in product(*([(-px,px)]*4+[(-1,1)]*2))]


def bounds(values):
    return f'[{min(values):.1f}, {max(values):.1f}]'


def raster(pdf):
    import pymupdf
    import numpy as np
    if hashlib.sha256(pdf.read_bytes()).hexdigest()!='c12227f870d471f8c4b451d2d6700fb8a5dcec73f0ea5f8a3fc3f8fea47613b8':
        raise ValueError('Expected the S300E report')
    doc=pymupdf.open(pdf)
    table=' '.join(doc[28].get_text().split())
    for row,bot in zip(ROWS,[870,885,930,881,882],strict=True):
        n,_,_,hour,span,_,_,start,stop,stated=row
        assert start in table and f'{minutes(stop)//60%24:02d}:{stop[-2:]}' in table
        assert f'{stated:,}' in table
        page=doc[17+n]
        pic=pymupdf.Pixmap(doc,page.get_images()[0][0])
        rgb=np.frombuffer(pic.samples,dtype=np.uint8).reshape(pic.height,pic.width,3).astype(int)
        # Find ticks just above the bottom border, dropping the y labels.
        dark=(rgb[bot-10:bot-2].max(axis=2)<80).sum(axis=0)
        cols=np.flatnonzero(dark>=6)
        cols=cols[cols>=190]
        ticks=np.array([v.mean() for v in np.split(cols,np.where(np.diff(cols)>1)[0]+1)])
        if n==12:
            ticks=ticks[:-1]  # Unlabelled right border beyond 07.
        hours=np.arange(hour,hour+span+1,2 if n==13 else 1)
        assert len(ticks)==len(hours)
        scale,origin=np.polyfit(ticks,60*hours,1)
        r,g,b=rgb[60:bot-5].transpose(2,0,1)
        def peak(mask,l,u):
            count=mask[:,l:u].sum(axis=0)
            assert count.max()>100
            return l+np.flatnonzero(count==count.max()).mean()
        on=peak((r-g>10)&(b-g>0)&(g>75)&(r>145),208,350)
        off=peak((r-b>45)&(g-b>24)&(r>180)&(g>123),1290,1410)
        x,y=np.array([on,off])*scale+origin
        print(n,len(ticks),f'{on:.1f} {off:.1f} {y-x:.1f} {minutes(start)-x:.1f} {minutes(stop)-y:.1f}')
        assert abs(y-x-compare(row)[2])<4


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    print('Fig table_span stated plot_span start_offset end_offset excess (min)')
    for row in ROWS:
        print(row[0],*(f'{v:.1f}' for v in compare(row)))
    A,B=ROWS[:2]
    print('7 May CATS minus DTAG start offset (min)',round(compare(B)[3]-compare(A)[3],1))
    for px in (4,8):
        variants=[corners(r,px) for r in ROWS]
        print('Column variation',px,'px, table variation 1 min per endpoint')
        print('Start offset difference',bounds([b[3]-a[3] for a,b in product(*variants[:2])]))
        for row,results in zip(ROWS,variants,strict=True):
            print(row[0],'plot span minus table span',bounds([v[5] for v in results]))
    if len(sys.argv)>1:
        print('PDF recheck. Fig ticks on_px off_px span start_offset end_offset')
        raster(Path(sys.argv[1]))
