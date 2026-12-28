"""Post-score check by original reading, suggested in the review of #3988."""
from pathlib import Path
import sys
from fractions import Fraction

sys.path.insert(0,str(Path(__file__).resolve().parent))
from result import HERE,read,changed,upper


def main():
    _,_,h,m,base,*_=next(x.split() for x in (HERE/'panel.txt').read_text().splitlines()
                          if x.startswith('total '))
    h,m,base=map(int,(h,m,base))
    draw=read(HERE/'draw.csv')
    rows=read(HERE/'refits.csv')
    assert draw.keys()==rows.keys() and all(x['status']=='ok' for x in rows.values())
    sizes=(m-base,base)
    n,r=[0,0],[0,0]
    for k,x in rows.items():
        old=changed(x['before'],x['fixed'])
        assert old==int(draw[k]['lost'])
        new=changed(x['before'],x['new'])
        n[old]+=1
        r[old]+=int(old!=new)
    estimates=[Fraction(size*count,number) for size,count,number in zip(sizes,r,n)]
    bounds=[upper(*arg) for arg in zip(sizes,n,r)]
    print('conditional on the two sample sizes')
    for group,size,number,count,estimate,maximum in zip(['retained to lost','lost to retained'],
                                                         sizes,n,r,estimates,bounds):
        print(group,'population',size,'sample',number,'switched',count,
              'estimate',float(estimate),'upper count',maximum,'upper share',f'{100*maximum/size:.3f}%')
    net=base+estimates[0]-estimates[1]
    print('original losses',base,f'{100*base/h:.4f}% of H')
    print('estimated refitted losses',float(net),f'{100*float(net)/h:.4f}% of H')
    print('relative increase',f'{100*float(net-base)/base:.4f}%')
    print('one-sided upper count of refitted losses',base+bounds[0],f'{100*(base+bounds[0])/h:.4f}% of H')
    print('unstratified expansion of net change',
          f'{base+m*(r[0]-r[1])/sum(n):.3f} estimated losses')
    print('overall upper count / original losses, scale comparison only',
          f'{100*upper(m,sum(n),sum(r))/base:.3f}%')


if __name__=='__main__':
    main()
