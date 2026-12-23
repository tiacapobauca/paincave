"""Elements reals del mapa vora cada carretera: penyals, murs i marges, carrers, arbres, olivars, cims (assets/roads/<k>.x.bin)"""
from near import *
from PIL import Image, ImageDraw
import sys
W={'motorway':9,'primary':7,'secondary':6,'tertiary':6,'unclassified':4.6,'residential':5,'living_street':4.6,'service':3.8,'pedestrian':4,'unknown':3.4,'track':2.8,'path':1.1,'footway':1.4,'steps':1.6,'cycleway':2}
DIRT={'track','path'}; SKIP={'bridge'}
for k in sys.argv[1:]:
    h=H(k); la,lo=h['lat0'],h['lon0']; KX=111320*np.cos(np.radians(la)); KY=110574
    idx=json.load(open('idx.json')); e=next(v for v in idx.values() if v['file']==k)
    # traçat definitiu de l'app (descodificat)
    P=[];i=0;v=[0,0,0]; s=e['p']
    while i<len(s):
        for c in range(3):
            r=sh=0
            while True:
                b=ord(s[i])-63;i+=1;r|=(b&31)<<sh;sh+=5
                if b<32:break
            v[c]+=~(r>>1) if r&1 else r>>1
        P.append(tuple(v))
    L=shapely.LineString([((p[1]/1e6-lo)*KX,(p[0]/1e6-la)*KY) for p in P]); B=L.buffer(1)
    def geo(r): return shapely.transform(shapely.from_wkb(r['geometry']),lambda a:np.c_[(a[:,0]-lo)*KX,(a[:,1]-la)*KY])
    bb=L.bounds; 
    def near(f,lim):
        for r in T[f]:
            x0=(r['bbox']['xmin']-lo)*KX if r.get('bbox') else None
            g=geo(r)
            if g.bounds[0]>bb[2]+lim or g.bounds[2]<bb[0]-lim or g.bounds[1]>bb[3]+lim or g.bounds[3]<bb[1]-lim: continue
            if g.distance(L)<=lim: yield r,g
    def lines(g,lim,tol):
        g=g.intersection(L.buffer(lim)) if lim else g
        if g.geom_type in('Polygon','MultiPolygon'): g=g.boundary
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='LineString' and q.length>3: yield [int(round(c*10)) for c in shapely.get_coordinates(q.simplify(tol)).ravel()]
    O=dict(cl=[],wl=[],rd=[],tr=[],pw=[],pk=[],vp=[],bs=[])
    st=6; x0=int(bb[0]-420);y1=int(bb[3]+420);nx=int((bb[2]-bb[0]+840)/st);ny=int((bb[3]-bb[1]+840)/st); im=Image.new('L',(nx,ny),0);dr=ImageDraw.Draw(im); px=lambda a:[((x-x0)/st,(y1-y)/st) for x,y in a]
    def fill(g,v):
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon' and q.area>30: dr.polygon(px(q.exterior.coords),fill=v)
    for r,g in near('use',400):
        if r['class'] in('orchard',): fill(g,3)
        if r['class']=='vineyard': fill(g,6)
    for r,g in near('land',900):
        c=r['class']
        if c=='cliff': O['cl']+=list(lines(g,900,1.2))
        if c=='tree' and g.distance(L)<350: O['tr']+=[int(round(g.x*10)),int(round(g.y*10))]
        if c=='tree_row' and g.distance(L)<350:
            for q in getattr(g,'geoms',[g]):
                for d in np.arange(0,q.length,7): t=q.interpolate(d); O['tr']+=[int(t.x*10),int(t.y*10)]
    for r in T['land']:
        if r['class']=='peak' and nm(r):
            g=geo(r)
            if g.distance(L)<4500: O['pk'].append([int(g.x),int(g.y),int(r.get('elevation') or 0),nm(r)])
    for r,g in near('infra',350):
        c=r['class']
        if c in('retaining_wall','wall','fence','hedge'): t={'retaining_wall':0,'wall':1,'fence':2,'hedge':3}[c]; O['wl']+=[[t]+l for l in lines(g,350,0.6)]
        elif c=='parking' and g.geom_type!='Point': fill(g,1)
        elif c in('power_pole','utility_pole'): O['pw']+=[int(g.x*10),int(g.y*10)]
        elif c=='viewpoint' and nm(r) and g.distance(L)<60: O['vp'].append([round(L.project(g.centroid)),nm(r)])
        elif c=='bus_stop' and g.distance(L)<25: O['bs'].append([round(L.project(g.centroid))])
    M=L.buffer(4.5)
    for r,g in near('seg2',600):
        c=r.get('class')
        if c not in W: continue
        if c in('path','footway','steps') and g.distance(L)>150: continue
        # l'eix de la nostra carretera no es repeteix
        gg=g.difference(L.buffer(3.2)) if g.intersection(M).length<0.6*g.length or g.intersection(M).length<25 else g.difference(M)
        for l in lines(gg,600 if c not in('path','footway','steps') else 150,0.5): 
            O['rd'].append([int(W[c]*10),1 if c in DIRT else 0]+l); dr.line(px(np.array(l).reshape(-1,2)/10),fill=2 if c in DIRT else 1,width=1)
    for r,g in near('water',300):
        if r['class']=='swimming_pool': fill(g,4)
    for r,g in near('bld',330): fill(g,5)
    O['gs']=[]
    for r,g in near('places',35):
        c=str((r.get('taxonomy') or {}).get('primary'))
        if c=='gas_station':
            s0=L.project(g);q0,q1=L.interpolate(s0),L.interpolate(min(L.length,s0+2)); O['gs'].append([round(s0),-1 if (q1.x-q0.x)*(g.y-q0.y)-(q1.y-q0.y)*(g.x-q0.x)>0 else 1,round(g.distance(L)),nm(r)])
    # murs reals a tocar de la carretera: [banda, d0, d1]
    pw=[]
    for w in O['wl']:
        if w[0]>1: continue
        a=np.array(w[1:]).reshape(-1,2)/10; ln=shapely.LineString(a)
        run=None
        for d in np.arange(0,ln.length+.1,3):
            p=ln.interpolate(d); s0=L.project(p); off=p.distance(L); q0,q1=L.interpolate(s0),L.interpolate(min(L.length,s0+2)); sd=-1 if (q1.x-q0.x)*(p.y-q0.y)-(q1.y-q0.y)*(p.x-q0.x)>0 else 1
            if off<8: 
                if run and run[0]==sd and abs(s0-run[2])<12: run[1]=min(run[1],s0);run[2]=max(run[2],s0)
                else: run=[sd,s0,s0]; pw.append(run)
            else: run=None
    O['rw']=[[a,int(b),int(c)] for a,b,c in pw if c-b>4]
    raw=np.asarray(im,np.uint8); O['m']=dict(x0=x0,y1=y1,st=st,nx=nx,ny=ny)
    hj=json.dumps(O,ensure_ascii=False,separators=(',',':')).encode(); hj+=b' '*(-len(hj)%4)
    gz=gzip.compress(struct.pack('<I',len(hj))+hj+raw.tobytes(),9,mtime=0); open(f'../assets/roads/{k}.x.bin','wb').write(gz)
    print(k,len(gz)//1024,'KB',{a:len(b) for a,b in O.items()},'murs carretera m',sum(c-b for _,b,c in O['rw']),O['gs'],O['rw'][:12],round(L.length))
