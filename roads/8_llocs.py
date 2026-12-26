"""Coll de sa Batalla i Santuari de Lluc: allarga la ruta fins a la plaça dels Pelegrins (index.html) i afegeix a
assets/roads/lluc.x.bin els edificis amb la planta real d'OpenStreetMap i la teulada calculada (camp «pb»).
S'executa després de 7_elements.py, que torna a escriure lluc.x.bin amb el traçat nou: python3 8_llocs.py ruta | edificis"""
import json,re,sys,gzip,struct,numpy as np,shapely
from scipy.spatial import Delaunay
from scipy.interpolate import splprep,splev
APP='../index.html'
def dec(s):
    P=[];i=0;v=[0,0,0]
    while i<len(s):
        for c in range(3):
            r=sh=0
            while True:
                b=ord(s[i])-63;i+=1;r|=(b&31)<<sh;sh+=5
                if b<32:break
            v[c]+=~(r>>1) if r&1 else r>>1
        P.append(tuple(v))
    return P
def enc(P):
    o=[];a=(0,0,0)
    for p in P:
        for c in range(3):
            v=p[c]-a[c];v=~(v<<1) if v<0 else v<<1
            while v>=32:o.append(chr((32|(v&31))+63));v>>=5
            o.append(chr(v+63))
        a=p
    return ''.join(o)
h=open(APP).read();line=next(l for l in h.split('\n') if l.startswith('const MCA_ROADS = '));M=json.loads(line[len('const MCA_ROADS = '):].rstrip().rstrip(';'))
e=next(m for m in M if m['file']=='lluc');P=dec(e['p']);la,lo=P[0][0]/1e6,P[0][1]/1e6;KX=111320*np.cos(np.radians(la));KY=110574
xy=lambda p:((p[1]/1e6-lo)*KX,(p[0]/1e6-la)*KY)
# de la cruïlla de l'aparcament a la plaça: rotonda de l'arbre i entrada entre els Porxets i el punt d'informació
EXT=[(-1464,5616.4),(-1475,5618.2),(-1486,5624),(-1494,5632.5),(-1497.4,5643),(-1496.6,5654),(-1496.8,5662),(-1501,5669.8),(-1506.6,5676.5),(-1509.4,5684),(-1511.2,5692),(-1512.8,5702),(-1514.2,5712)]
if sys.argv[1]=='ruta':
    i=next(i for i,p in enumerate(P) if np.hypot(xy(p)[0]+1454.6,xy(p)[1]-5616.6)<14); P=P[:i]
    A=np.array([xy(p) for p in P[-3:]]+EXT);tck,_=splprep(A.T,s=1.5);X,Y=splev(np.linspace(0,1,800),tck);d=np.r_[0,np.hypot(np.diff(X),np.diff(Y)).cumsum()]
    d0=np.interp(0,[0],[0])+shapely.LineString(np.c_[X,Y]).project(shapely.Point(A[2])); D=np.linspace(d0,d[-1],int((d[-1]-d0)/6)+1)[1:]; e0=P[-1][2]
    for q in D: x,y=np.interp(q,d,X),np.interp(q,d,Y);t=(q-d0)/(d[-1]-d0);P.append((round((y/KY+la)*1e6),round((x/KX+lo)*1e6),round(e0+(4800-e0)*min(1,t*1.7))))
    e['p']=enc(P);L=shapely.LineString([xy(p) for p in P]);e['desc']='El port més popular de la Serra: de Caimari al coll de sa Batalla entre marges, oliveres i alzines, i baixada fins a la plaça dels Pelegrins del santuari de Lluc'
    e['marks']=[m for m in e['marks'] if 'LLUC' not in m[1]]+[[int(L.project(shapely.Point(-1405,5642))),'SANTUARI DE LLUC']]
    open(APP,'w').write(h.replace(line,'const MCA_ROADS = '+json.dumps(M,ensure_ascii=False,separators=(',',':'))+';'));print('llargada',round(L.length),e['marks']);sys.exit()
import pyarrow.parquet as pq
B=pq.read_table('bld.parquet').to_pylist();U=pq.read_table('use.parquet').to_pylist()
geo=lambda r:shapely.transform(shapely.from_wkb(r['geometry']),lambda a:np.c_[(a[:,0]-lo)*KX,(a[:,1]-la)*KY])
nm=lambda r:(r.get('names') or {}).get('primary') or ''
dens=lambda c,st:np.vstack([np.linspace(a,b,max(1,int(np.ceil(np.hypot(*(b-a))/st))),endpoint=False) for a,b in zip(c[:-1],c[1:])])
def mesh(g,sl,cap,eave=.45,step=1.6):
    rings=[(g.buffer(eave,join_style=2,mitre_limit=3),-eave*sl)];k=0
    while True:
        q=g.buffer(-k*step,join_style=2,mitre_limit=3)
        if q.is_empty or k*step*sl>cap: break
        rings.append((q,k*step*sl));k+=1
        if not sl: break
    V=[];Z=[]
    for q,z in rings:
        for p in getattr(q,'geoms',[q]):
            for r in [p.exterior,*p.interiors]: c=dens(np.array(r.coords),3 if sl else 8);V.append(c);Z+=[z]*len(c)
    V=np.vstack(V);V+=np.random.default_rng(1).normal(0,.004,V.shape);T=Delaunay(V).simplices;O=rings[0][0].buffer(.02);T=T[[O.contains(shapely.Point(V[t].mean(0))) for t in T]]
    ed=[(np.array(a),np.array(b)) for p in getattr(g,'geoms',[g]) for r in [p.exterior,*p.interiors] for a,b in zip(r.coords[:-1],r.coords[1:]) if np.hypot(a[0]-b[0],a[1]-b[1])>.5]
    ls=[shapely.LineString(x) for x in ed];N=[]
    for i,t in enumerate(T):
        a,b,c=V[t]
        if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0: T[i]=t[::-1]
        m=shapely.Point(V[t].mean(0));j=int(np.argmin([l.distance(m) for l in ls]));f=ed[j][1]-ed[j][0];f=f/np.hypot(*f);n=np.array([-f[1],f[0]]);n=n if n@(np.array(m.coords[0])-ed[j][0])>0 else -n
        N.append(int(round(np.arctan2(n[1],n[0])*100)) if np.ptp([Z[k] for k in t])>.02 else 999)
    return dict(v=[int(round(q*10)) for x,z in zip(V,Z) for q in (*x,z*10)],t=[int(i) for i in T.ravel()],n=N)       # z en cm
ring=lambda r:[int(round(q*10)) for p in list(r.coords)[:-1] for q in p]
O=[]
for r in B:
    g=geo(r);c=g.centroid;lluc=np.hypot(c.x+1500,c.y-5740)<235;coll=np.hypot(c.x+1048,c.y-4685)<45
    if not(lluc or coll): continue
    g=shapely.make_valid(shapely.geometry.polygon.orient(g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area))).simplify(.35);n=nm(r);a=g.area;hh=r.get('height') or 0
    k='casa';H=max(3.1,min(hh,6));nf=1
    if n=='Santuari de Lluc': k,H,nf='santuari',13.2,4
    elif n=='els Porxets': k,H,nf='porxets',6.4,2
    elif n=='Acolliment': k,H='cobert',4.2
    elif 1500<a<1650: k,H,nf='ala',7.0,2
    elif 700<a<760 and c.y>5700: k,H,nf='escola',9.6,3
    elif coll and a>200: k,H='benzinera',4.6
    elif coll and a>100: k,H='bar',3.7
    elif 'Amitger' in n or 'Can Maria' in n or 280<a<290: H,nf=5.6,2
    O.append(dict(k=k,h=int(H*10),f=nf,p=ring(g.exterior),i=[ring(q) for q in g.interiors],r=mesh(g,*((0,0) if k in('benzinera',) else (.36,3.4)),step=1.6)))
    print(k,n,round(a),len(O[-1]['r']['t'])//3)
for r in U:
    if nm(r) in('Plaça dels Peregrins',"Plaça del Bisbe Pere-Joan Campins",'Jardí de la Magnòlia'):
        g=geo(r);O.append(dict(k='paviment',h=0,f=0,p=ring(g.exterior),i=[],r=mesh(g,0,0,eave=.01)))
f='../assets/roads/lluc.x.bin';b=gzip.decompress(open(f,'rb').read());n=struct.unpack('<I',b[:4])[0];X=json.loads(b[4:4+n]);X['pb']=O;j=json.dumps(X,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
z=gzip.compress(struct.pack('<I',len(j))+j+b[4+n:],9,mtime=0);open(f,'wb').write(z);print(len(O),'edificis',len(z)//1024,'KB')
