import json,numpy as np,shapely,pyarrow.parquet as pq,collections,sys,struct,gzip,ele
from shapely.ops import nearest_points
R=json.load(open('paths.json'))
def H(k):
    b=gzip.decompress(open(f'../assets/roads/{k}.bin','rb').read()); n=struct.unpack('<I',b[:4])[0]; return json.loads(b[4:4+n])
T={f:pq.read_table(f+'.parquet').to_pylist() for f in ['infra','land','use','seg2','places','water','bld']}
def nm(r): 
    n=r.get('names'); return n and n.get('primary')
if __name__=='__main__':
    for k in sys.argv[1:]:
        h=H(k); la,lo=h['lat0'],h['lon0']; KX=111320*np.cos(np.radians(la)); L=shapely.LineString([((p[0]-lo)*KX,(p[1]-la)*110574) for p in R[k]])
        print('==',k,round(L.length)); C=collections.Counter()
        for f,lim in (('infra',60),('land',60),('use',60),('seg2',60),('places',90),('water',60),('bld',90)):
            for r in T[f]:
                g=shapely.from_wkb(r['geometry']); g=shapely.transform(g,lambda a:np.c_[(a[:,0]-lo)*KX,(a[:,1]-la)*110574]); d=g.distance(L); n=nm(r); c=r.get('class') or str((r.get('taxonomy') or {}).get('primary'))
                big=c in('peak','saddle') 
                if d<lim: C[(f,c)]+=1
                if n and (d<lim or big and d<2500) and f!='seg2': print(round(L.project(g.centroid)),round(d),f,c,n)
        print(C)
