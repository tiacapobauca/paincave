import pyarrow.parquet as pq,struct,heapq,math,collections,json
t=pq.read_table('seg.parquet').to_pylist()
def pt(g): n=struct.unpack('<I',g[5:9])[0]; f=struct.unpack('<%dd'%(2*n),g[9:9+16*n]); return list(zip(f[::2],f[1::2]))
KX=111320*math.cos(math.radians(39.8)); KY=110574
W=dict(primary=1,secondary=1,tertiary=1.05,trunk=1,unclassified=1.6,residential=2,living_street=2.5,service=4)
G=collections.defaultdict(list); POS={}
for s in t:
    w=W.get(s['class'])
    if not w: continue
    P=pt(s['geometry']); cum=[0]
    for a,b in zip(P,P[1:]): cum.append(cum[-1]+math.hypot((b[0]-a[0])*KX,(b[1]-a[1])*KY))
    L=cum[-1]
    def at(d):
        for i in range(len(P)-1):
            if cum[i+1]>=d-1e-6: f=(d-cum[i])/max(1e-9,cum[i+1]-cum[i]); return (P[i][0]+(P[i+1][0]-P[i][0])*f,P[i][1]+(P[i+1][1]-P[i][1])*f)
        return P[-1]
    cs=sorted(s['connectors'],key=lambda c:c['at'])
    for c in cs: POS.setdefault(c['connector_id'],at(c['at']*L))
    fl=[f for f in (s['road_flags'] or [])]
    for a,b in zip(cs,cs[1:]):
        da,db=a['at']*L,b['at']*L; sub=[at(da)]+[P[i] for i in range(len(P)) if da+.05<cum[i]<db-.05]+[at(db)]
        nm=(s['names'] or {}).get('primary'); info=(nm,s['class'],[str(q) for q in fl])
        G[a['connector_id']].append((b['connector_id'],(db-da)*w,sub,info)); G[b['connector_id']].append((a['connector_id'],(db-da)*w,sub[::-1],info))
main=max((lambda:0,),key=lambda x:0)
def near(ll,ok=('primary','secondary','tertiary')):
    lat,lon=ll; best=None
    for k,p in POS.items():
        if not any(e[3][1] in ok for e in G[k]): continue
        d=math.hypot((p[0]-lon)*KX,(p[1]-lat)*KY)
        if best is None or d<best[0]: best=(d,k)
    return best
def path(way,ok=('primary','secondary','tertiary')):
    out=[];names=collections.OrderedDict(); ks=[near(w,ok) for w in way]; print('  snap',[round(k[0]) for k in ks])
    for (_,a),(_,b) in zip(ks,ks[1:]):
        D={a:0};Pv={};H=[(0,a)]
        while H:
            d,u=heapq.heappop(H)
            if u==b: break
            if d>D[u]: continue
            for v,w,sub,info in G[u]:
                if d+w<D.get(v,1e18): D[v]=d+w;Pv[v]=(u,sub,info);heapq.heappush(H,(d+w,v))
        if b not in Pv: print('NO PATH');return
        chain=[];u=b
        while u!=a: chain.append(Pv[u]);u=Pv[u][0]
        for u,sub,info in chain[::-1]:
            out+=sub if not out else sub[1:]
            names[(info[0],info[1],tuple(info[2]))]=names.get((info[0],info[1],tuple(info[2])),0)+sum(math.hypot((q[0]-p[0])*KX,(q[1]-p[1])*KY) for p,q in zip(sub,sub[1:]))
    L=sum(math.hypot((q[0]-p[0])*KX,(q[1]-p[1])*KY) for p,q in zip(out,out[1:]))
    print('  len',round(L),'pts',len(out)); 
    for k,v in names.items(): print('   ',round(v),k)
    return out
R={}
OK3=('primary','secondary','tertiary')
for k,w in dict(lluc=[(39.7690,2.9003),(39.8215,2.8850)],calobra=[(39.8515,2.8000),(39.8290,2.8170)],puigmajor=[(39.7700,2.7160),(39.8010,2.7830)],
  formentor=[(39.9095,3.0835),(39.9612,3.2125)],pollenca=[(39.9075,3.0820),(39.8540,3.1220)],soller=[(39.7600,2.7120),(39.7290,2.6960)]).items():
    print(k); R[k]=path(w,OK3+(('unclassified','service') if k in('lluc','calobra','formentor') else ()))
json.dump(R,open('paths.json','w'))
print('=====')
R={}
S2=('primary','secondary'); S3=S2+('tertiary',)
for k,w,ok in [('lluc',[(39.7703,2.9017),(39.8215,2.8850)],S3),('calobra',[(39.8520,2.8010),(39.8290,2.8170)],S3),('puigmajor',[(39.7740,2.7130),(39.8060,2.7960)],S2),
  ('formentor',[(39.9075,3.0820),(39.9612,3.2125)],S3+('unclassified',)),('pollenca',[(39.9075,3.0820),(39.8540,3.1190)],S2)]:
    print(k); R[k]=path(w,ok); print(R[k][0],R[k][-1])
json.dump(R,open('paths.json','w'))
