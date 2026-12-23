import json,numpy as np,math,gzip,struct,io,os,sys,ele
from PIL import Image
from scipy.ndimage import map_coordinates,uniform_filter,zoom
import pyarrow.parquet as pq, shapely
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','roads'); os.makedirs(OUT,exist_ok=True)
R=json.load(open('paths.json')); zc=np.load('cov.npz');COV=zc['a'];TC=zc['t']; zs=np.load('s2.npz');S2=zs['a'];TS=zs['t']
B=pq.read_table('bld.parquet').to_pydict(); geo=shapely.from_wkb(B['geometry']); cen=shapely.get_coordinates(shapely.centroid(geo))
CFG=dict(
 lluc=dict(name='Caimari – Lluc',place='Coll de sa Batalla · Ma-2130',cut=(0,1e9),top=577,desc='El port més popular de la Serra: de Caimari al coll de sa Batalla entre marges, oliveres i alzines, i baixada fins al santuari de Lluc',
   marks=[(39.7760,2.8990,'CAIMARI'),(None,'max','COLL DE SA BATALLA'),(39.8209,2.8852,'SANTUARI DE LLUC')]),
 calobra=dict(name='Sa Calobra',place='Coll dels Reis · Ma-2141',cut=(0,9725),desc='El port més famós de Mallorca: del port de sa Calobra al coll dels Reis, 26 revolts i el nus de sa Corbata',marks=[('knot',0,'NUS DE SA CORBATA'),(None,'max','COLL DELS REIS')]),
 puigmajor=dict(name='Puig Major des de Sóller',place='Ma-10',cut=(1500,14790),desc='El port més llarg de l’illa: de Sóller al túnel de Monnàber, amb la vall i la mar al darrere',marks=[(None,'end','TÚNEL DE MONNÀBER')],tun=[(4720+10083*.5874-300,4720+10083*.5894-300)]),
 formentor=dict(name='Cap de Formentor',place='Ma-2210',cut=(0,1e9),desc='Del Port de Pollença al far: dos ports curts, pins i penya-segats damunt la mar',marks=[(39.9293,3.1113,'MIRADOR ES COLOMER'),(None,'end','FAR DE FORMENTOR')],tun=[(8477+10746*.4973,8477+10746*.5155)]),
 pollenca=dict(name='Badia de Pollença',place='Ma-2220 · carretera plana',cut=(0,1e9),desc='Carretera completament plana arran de mar, del Port de Pollença a Alcúdia: ideal per rodar i fer sèries',marks=[(None,'end','ALCÚDIA')]))
def enc(vals):
    out=[]
    for v in vals:
        v=int(v); v=~(v<<1) if v<0 else v<<1
        while v>=32: out.append(chr((32|(v&31))+63)); v>>=5
        out.append(chr(v+63))
    return ''.join(out)
def smp(A,T,lon,lat,order=1): return map_coordinates(A,[(lat-T[5])/T[4]-.5,(lon-T[2])/T[0]-.5],order=order,mode='nearest')
idx={}
for k,c in CFG.items():
    s,lo,la=ele.resample(R[k]); z0,e=ele.fit(s,lo,la,tunnels=c.get('tun',()))
    if 'top' in c: e=e+(c['top']-e.max())*np.exp(-((s-s[e.argmax()])/1500)**2)
    if k=='pollenca': e=np.maximum(uniform_filter(e,25),1.2)
    m=(s>=c['cut'][0])&(s<=c['cut'][1]); s=s[m]-s[m][0];lo=lo[m];la=la[m];e=np.maximum(e[m],1.2)
    g=np.gradient(e,s)*100
    # 10 m points
    q=slice(None,None,2); LA=np.round(la[q]*1e6).astype(int);LO=np.round(lo[q]*1e6).astype(int);EE=np.round(e[q]*10).astype(int)
    st=np.stack([np.diff(LA,prepend=0),np.diff(LO,prepend=0),np.diff(EE,prepend=0)],1).ravel()
    kx=111320*math.cos(math.radians(LA[0]/1e6));ky=110574;lon0=LO[0]/1e6;lat0=LA[0]/1e6
    X=(lo-lon0)*kx;Y=(la-lat0)*ky
    marks=[]
    for a in c['marks']:
        if a[0]=='knot':   # self crossing
            P=np.stack([X,Y],1)[::2];d=np.hypot(P[:,None,0]-P[None,:,0],P[:,None,1]-P[None,:,1]);i,j=np.indices(d.shape);d[(j-i)<8]=9e9;w=np.where(d<9);i0=(w[0]+w[1]).argmax() if len(w[0]) else 0;D=s[::2][w[0][i0]] if len(w[0]) else 0; print('knot',D)
        elif a[1]=='max': D=s[e.argmax()]
        elif a[1]=='end': D=s[-1]-30
        else: D=s[np.hypot((la-a[0])*ky,(lo-a[1])*kx).argmin()]; print(a[2],round(D),round(np.hypot((la-a[0])*ky,(lo-a[1])*kx).min()))
        marks.append([int(D),a[2]])
    idx[k]=dict(id='mca-'+k,file=k,name=c['name'],place=c['place'],desc=c['desc'],marks=marks,p=enc(st))
    print(k,'len %d asc %d top %d gmax100 %.1f avg %.1f'%(s[-1],np.maximum(np.diff(e),0).sum(),e.max(),np.max([(e[i+20]-e[i]) for i in range(len(e)-20)]),(e.max()-e[0])/max(1,s[e.argmax()])*100))
    # grids: x east, row 0 = north
    def grid(mg,st):
        x0=math.floor((X.min()-mg)/st)*st;x1=X.max()+mg;y1=math.ceil((Y.max()+mg)/st)*st;y0=Y.min()-mg
        nx=int((x1-x0)/st)+1;ny=int((y1-y0)/st)+1;gx=x0+np.arange(nx)*st;gy=y1-np.arange(ny)*st
        lo_,la_=np.meshgrid(lon0+gx/kx,lat0+gy/ky);return dict(x0=x0,y1=y1,st=st,nx=nx,ny=ny),lo_,la_
    buf=bytearray();H={}
    def put(n,meta,a):
        while len(buf)%4: buf.append(0)
        meta['o']=len(buf);buf.extend(a.tobytes());meta['n']=len(a.tobytes());H[n]=meta
    sea=lambda lo_,la_:(smp(COV,TC,lo_,la_,0)==80)|(smp(COV,TC,lo_,la_,0)==0)
    gm,lo_,la_=grid(1300,30);h=smp(ele.A,ele.T,lo_,la_);h=np.where(sea(lo_,la_)&(h<1.5),-7,np.maximum(h,.6));q=np.round(h*4).astype('<i2')
    put('dem',gm,np.diff(q,axis=1,prepend=0).astype('<i2'))
    fine=gm
    gm,lo_,la_=grid(1300,20);cv=smp(COV,TC,lo_,la_,0);cl=np.zeros_like(cv);
    for a,b in((10,1),(20,2),(30,3),(40,4),(50,5),(60,6),(80,7),(0,7),(90,3)): cl[cv==a]=b
    put('cov',gm,cl.astype('u1'))
    gm,lo_,la_=grid(9000,150);H9=uniform_filter(ele.A.astype(float),3);h=smp(H9,ele.T,lo_,la_);h=np.where(sea(lo_,la_)&(h<1.5),-30,h);q=np.round(h).astype('<i2')
    put('far',gm,np.diff(q,axis=1,prepend=0).astype('<i2'))
    def col(lo_,la_,blur):
        o=[]
        i=S2[3]
        for b in range(3):
            a=S2[b].astype('f4'); a=uniform_filter(a,blur) if blur>1 else a
            o.append(smp(a,TS,lo_,la_))
        o=np.stack(o,-1); w=sea(lo_,la_)|(o.sum(-1)<60); o[w]=(180,330,420)
        return np.clip((np.clip(o,0,None)/4200)**(1/2.2)*255,0,255).astype('u1')
    def crop(lo_,la_): pass
    put('farc',{},col(lo_,la_,15))
    gm,lo_,la_=grid(1300,10);im=Image.fromarray(col(lo_,la_,1)); mx=max(im.size)
    im.save(f'{OUT}/{k}.webp','WEBP',quality=84,method=6);sat=dict(x0=gm['x0'],y1=gm['y1'],w=gm['nx']*gm['st'],h=gm['ny']*gm['st'])
    # buildings: oriented rectangles within 320 m
    bx=(cen[:,0]-lon0)*kx;by=(cen[:,1]-lat0)*ky;bl=[]
    from scipy.spatial import cKDTree
    d,_=cKDTree(np.stack([X,Y],1)).query(np.stack([bx,by],1),distance_upper_bound=320)
    for i in np.where(np.isfinite(d))[0]:
        P=shapely.transform(geo[i],lambda a:np.stack([(a[:,0]-lon0)*kx,(a[:,1]-lat0)*ky],1));r=shapely.oriented_envelope(P)
        if r.geom_type!='Polygon' or P.area<18: continue
        C=np.array(r.exterior.coords);u=C[1]-C[0];v=C[2]-C[1];a,b=np.hypot(*u),np.hypot(*v)
        if b>a: a,b,u=b,a,v
        f=(P.area/(a*b))**.5; hh=B['height'][i] or (B['num_floors'][i] or 0)*3 or (6 if P.area>70 else 3.2)
        cx,cy=C[:4].mean(0); bl.append([round(cx*2),round(cy*2),round(a*f*10),round(b*f*10),round(math.atan2(u[1],u[0])*1000),round(min(hh,18)*10)])
    a=np.array(bl,dtype='<i2').reshape(-1,6) if bl and np.abs(np.array(bl)).max()<32767 else np.array(bl,dtype='<i4').reshape(-1,6)
    put('bld',dict(t=a.itemsize,c=len(a)),a)
    hj=json.dumps(dict(lat0=lat0,lon0=lon0,sat=sat,g=H),separators=(',',':')).encode();hj+=b' '*(-len(hj)%4)
    raw=struct.pack('<I',len(hj))+hj+bytes(buf);gz=gzip.compress(raw,9,mtime=0);open(f'{OUT}/{k}.bin','wb').write(gz)
    print('   bin',len(gz)//1024,'webp',os.path.getsize(f'{OUT}/{k}.webp')//1024,im.size,'bld',len(bl),'dem',H['dem']['nx'],H['dem']['ny'],'far',H['far']['nx'],H['far']['ny'])
json.dump(idx,open('idx.json','w'),ensure_ascii=False,separators=(',',':'));print(os.path.getsize('idx.json'))
