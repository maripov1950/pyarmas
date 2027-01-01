import json
from armas_ell import *
res=[]
n,arcs0=sample_arcs(100)
for k in [2,4,8,16,32,64]:
    arcs=arcs0+[(1,v) for v in range(4,4+k-2)]     # 1-tugundan qo'shimcha yoylar: k ni oshiradi, boshqa qatorlar to'ldirishli
    ta,PA=timeit(armas_A,n,arcs,True); tb,PB=timeit(armas_B,n,arcs,False)
    res.append(dict(k=k,tA=ta,tB=tb,paths=len(PA),same=PA==PB)); print(res[-1],flush=True)
json.dump(res,open('k.json','w'),indent=1)
