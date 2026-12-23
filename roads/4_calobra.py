import io,contextlib,json,re
src=open('3_tracat.py').read().split("R={}")[0]
exec(src)
import ele,numpy as np
R=json.load(open('paths.json'))
print('cal'); q=path([(39.8480661,2.7986788),(39.8180,2.8180)],('tertiary',)); 
s,lo,la=ele.resample(q); z0,e=ele.fit(s,lo,la); i=e.argmax(); print(e.max(),s[i],la[i],lo[i],[int(v) for v in np.interp(np.arange(8000,s[-1],250),s,e)])
R['calobra']=q
# nearest port nodes
c=[(math.hypot((p[0]-2.8000)*KX,(p[1]-39.8510)*KY),p,{x[3][1] for x in G[k]}) for k,p in POS.items()]
for x in sorted(c,key=lambda x:x[0])[:14]: print(x)
json.dump(R,open('paths.json','w'))
