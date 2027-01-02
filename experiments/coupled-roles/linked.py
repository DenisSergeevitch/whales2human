"""One checked role in arbitrary context, versus two linked roles. No data."""
from fractions import Fraction as R
from itertools import product
def mat(n,m,fn):return [[R(fn(i,j)) for j in range(m)] for i in range(n)]
def eye(n):return mat(n,n,lambda i,j:int(i==j))
def plus(a,b,d=1):return mat(len(a),len(a[0]),lambda i,j:a[i][j]+d*b[i][j])
def mm(*aa):
    a=aa[0]
    for b in aa[1:]:
        assert len(a[0])==len(b)
        a=mat(len(a),len(b[0]),lambda i,j:sum(a[i][h]*b[h][j] for h in range(len(b))))
    return a
def inv(a):
    n=len(a)
    c=[x+y for x,y in zip(a,eye(n))]
    for i in range(n):
        k=next(k for k in range(i,n) if c[k][i])
        c[i],c[k]=c[k],c[i]
        c[i]=[x/c[i][i] for x in c[i]]
        for k in range(n):
            if k!=i:c[k]=[x-c[k][i]*y for x,y in zip(c[k],c[i])]
    b=[x[n:] for x in c]
    assert mm(a,b)==eye(n)
    return b
def scale(a,x):return [[x*v for v in row] for row in a]
def diag(row):return mat(len(row),len(row),lambda i,j:row[i] if i==j else 0)
bits=(0,1)
states=tuple(product(bits,repeat=2))
q=R(13,25)
e=R(1,20)
r=(R(4,5),R(9,10))
pi=[[(e if x!=y else 1-e)/2 for x,y in states]]
w=[[z*r[y]/R(17,20) for z,(x,y) in zip(pi[0],states)]]
ones4=[[R(1)]]*4
ones2=[[R(1)]]*2
E=lambda x:diag([R(y==x) for _,y in states])
def chain(p):
    def entry(i,j):
        x,y=states[i]
        a,b=states[j]
        s=R(9,190) if x==y else R(9,10)
        return {(0,0):2-p-q-s,(1,0):p-q+s,(0,1):q-p+s,(1,1):p+q-s}[int(x!=a),int(y!=b)]/2
    P=mat(4,4,entry)
    assert mm(pi,P)==pi and mm(P,ones4)==ones4
    return P
def audit(p):
    P=chain(p)
    reverse=[sum(pi[0][i]*P[i][j] for i,(a,b) in enumerate(states) if b!=y)/pi[0][j]
             for j,(x,y) in enumerate(states)]
    assert (reverse==[q]*4)==(p==q)
    print("p",p,"reverse switch probs",*(str(z) for z in reverse))
    L=diag([r[y] for x,y in states])
    D=mm(P,L)
    F=plus(P,D,-1)
    Q=mm(inv(plus(eye(4),F,-1)),D)
    assert mm(w,Q)==w
    past=mat(2,4,lambda i,j:w[0][j] if states[j][1]==i else 0)
    bymark=mat(4,2,lambda i,j:states[i][1]==j)
    byrole=mat(4,2,lambda i,j:states[i][0]==j)
    V=mm(Q,bymark)
    U=mm(past,byrole)
    G=mm(past,V)
    A=mm(past,D,bymark)
    H=mm(past,Q,V)
    Z=mm(inv(U),A,inv(G),U)
    Fhat=plus(eye(2),Z,-1)
    Qhat=mm(inv(U),H,inv(G),U)
    Mh=[mm(inv(U),past,Q,E(y),V,inv(G),U) for y in bits]
    Dh=[mm(Z,m) for m in Mh]
    Phat=plus(Fhat,mm(Z,Qhat))
    assert plus(*Mh)==Qhat
    assert all(v>=0 for B in (Fhat,*Dh) for row in B for v in row)
    assert mm(Phat,ones2)==ones2
    assert mm([[R(1,2),R(1,2)]],Phat)==[[R(1,2),R(1,2)]]
    assert Phat[0][1]==Phat[1][0]==q
    assert all(mm([list(map(sum,zip(*U)))],Mh[y])==[U[y]] for y in bits)
    print("U",U,"P_rec",Phat)
    data=[]
    for label,T,Tm,B in (("retained",Q,Mh,G),("adjacent",D,Dh,A)):
        real={(x,y,i,j):w[0][2*i+x]*T[2*i+x][2*j+y] for x,y,i,j in product(bits,repeat=4)}
        pred={(x,y,i,j):U[x][i]*Tm[y][i][j] for x,y,i,j in product(bits,repeat=4)}
        def total(table,condition):
            return sum(v for a,v in table.items() if condition(*a))
        for x,y in product(bits,repeat=2):
            for t in real,pred:assert sum(t[x,y,i,j] for i,j in product(bits,repeat=2))==B[x][y]
        deltas=[]
        for keep in ((0,1,2),(0,1,3),(0,1,2,3)):
            dist=0
            for z in product(bits,repeat=len(keep)):
                match=lambda *key:tuple(key[h] for h in keep)==z
                dist+=abs(total(real,match)-total(pred,match))
            deltas.append(dist/2/sum(real.values()))
        assert deltas[0]>0 and (deltas[1]==0)==(p==q) and deltas[2]>0
        print(label,"TV(first,second,both)",*(str(x) for x in deltas))
        for event,cond in (("both_wrong",lambda x,y,i,j:x!=i and y!=j),("switch",lambda x,y,i,j:i!=j)):
            a,b=(total(t,cond)/sum(t.values()) for t in (real,pred))
            print(event,a,b,round(float(a),9),round(float(b),9))
        data.append((pred,U,G,A,H))
    return data
if __name__=="__main__":
    a=audit(R(12,25))
    b=audit(q)
    assert a==b
    print("All identities pass.")
