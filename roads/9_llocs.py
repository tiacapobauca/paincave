"""Llocs coneguts de Sa Calobra, Puig Major, Formentor i Badia de Pollença, amb plantes i línies d'OpenStreetMap.
  python3 9_llocs.py ruta      allarga dues rutes fins on acaben de veritat (boca del túnel de Monnàber, porta de Mallorca d'Alcúdia)
  python3 9_llocs.py dades     afegeix a assets/roads/<k>.x.bin: edificis (pb), esplanades (pl), molls (pr), murades (cw),
                               camins de mirador (ft), mar i platja reals (màscara 9 i 10, i distància a la vorera: cs)
S'executa després de 7_elements.py, que torna a escriure els .x.bin."""
import re,sys,numpy as np,shapely,json,gzip,struct
SRC=open('8_llocs.py').read()
exec(SRC.split("h=open(APP).read()")[0])                                   # dec, enc
exec(SRC[SRC.index("dens=lambda"):SRC.index("ring=lambda")])               # dens, mesh
ring=lambda r:[int(round(q*10)) for p in list(r.coords)[:-1] for q in p]
from scipy.interpolate import splprep,splev
h=open(APP).read();line=next(l for l in h.split('\n') if l.startswith('const MCA_ROADS = '));M=json.loads(line[len('const MCA_ROADS = '):].rstrip().rstrip(';'))
def road(k):
    e=next(m for m in M if m['file']==k);P=dec(e['p']);la,lo=P[0][0]/1e6,P[0][1]/1e6;KX=111320*np.cos(np.radians(la));KY=110574
    return e,P,la,lo,KX,KY,shapely.LineString([((p[1]/1e6-lo)*KX,(p[0]/1e6-la)*KY) for p in P])
if sys.argv[1]=='ruta':
    EXT={'puigmajor':([(5417.4,922.6),(5416.6,917.2),(5416.7,912.4),(5417.6,908.6)],8530),
         'pollenca':([(3084.6,-5884.8),(3090,-5888.4),(3093.6,-5894),(3095.8,-5901),(3098.6,-5907.6),(3102.6,-5912.2),(3107.4,-5914.2)],137)}
    for k,(E,z1) in EXT.items():
        e,P,la,lo,KX,KY,L=road(k)
        if np.hypot(*(np.array(L.coords[-1])-E[-1]))<3: print(k,'ja està allargada');continue
        A=np.array(list(L.coords[-3:])+E);tck,_=splprep(A.T,s=1);X,Y=splev(np.linspace(0,1,600),tck);d=np.r_[0,np.hypot(np.diff(X),np.diff(Y)).cumsum()]
        d0=shapely.LineString(np.c_[X,Y]).project(shapely.Point(A[2]));D=np.linspace(d0,d[-1],int((d[-1]-d0)/5)+1)[1:];e0=P[-1][2]
        for q in D: x,y=np.interp(q,d,X),np.interp(q,d,Y);P.append((round((y/KY+la)*1e6),round((x/KX+lo)*1e6),round(e0+(z1-e0)*(q-d0)/(d[-1]-d0))))
        e['p']=enc(P);print(k,round(L.length,1),'->',round(road(k)[6].length,1))
    nou='const MCA_ROADS = '+json.dumps(M,ensure_ascii=False,separators=(',',':'))+';'
    open(APP,'w').write(h.replace(line,nou));I=json.load(open('idx.json'))
    for v in I.values(): v['p']=next(m for m in M if m['file']==v['file'])['p']
    json.dump(I,open('idx.json','w'));sys.exit()
from near import T,nm
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
SITES={'calobra':[(-20,-40,75),(1497,-1782,20)],'puigmajor':[(1155,953,22)],'formentor':[(11085,6085,40)],'pollenca':[]}
LOTS={'calobra':[(-47,-46),(-16,-77),(32,65),(1509,-1771),(1486,-1741),(1634,-2208)],'puigmajor':[(1188,953),(1233,937)],'formentor':[(2395,2477),(11077,6055),(11117,6053)],'pollenca':[(-50,-140),(3068,-5925)]}
for k in SITES:
    e,P,la,lo,KX,KY,L=road(k);geo=lambda r:shapely.transform(shapely.from_wkb(r['geometry']),lambda a:np.c_[(a[:,0]-lo)*KX,(a[:,1]-la)*KY])
    f=f'../assets/roads/{k}.x.bin';b=gzip.decompress(open(f,'rb').read());n=struct.unpack('<I',b[:4])[0];X=json.loads(b[4:4+n]);m=X['m'];ras=np.frombuffer(b,np.uint8,m['nx']*m['ny'],4+n).reshape(m['ny'],m['nx']).copy()
    O=dict(pb=[],pl=[],pr=[],cw=[],ft=[])
    for r in T['bld']:
        g=geo(r);c=g.centroid
        if not any(np.hypot(c.x-x,c.y-y)<R for x,y,R in SITES[k]) or g.area<20: continue
        g=shapely.geometry.polygon.orient(g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area)).simplify(.3);far=k=='formentor'
        nf=2 if g.area>90 and not(k=='calobra' and c.y<-1000) else 1;H={1:3.5,2:6.6}[nf]
        O['pb'].append(dict(k='far' if far else 'bar' if 'coll dels reis' in (nm(r) or '').lower() else 'mirador' if 'Barques' in (nm(r) or '') else 'port' if k=='calobra' else 'casa',h=int(H*10),f=nf,p=ring(g.exterior),r=mesh(g,*((0,0) if far else (.36,2.6)),step=1.6)))
    for r in T['infra']:
        c=r['class'];g=None
        if c=='parking':
            g=geo(r)
            if g.geom_type=='Polygon' and any(g.centroid.distance(shapely.Point(q))<12 for q in LOTS[k]): O['pl'].append(ring(g.simplify(.6).exterior))
        elif c in('pier','breakwater','quay') and k in('formentor','pollenca'):
            g=geo(r)
            if g.distance(shapely.Point(0,-300))>1500: continue
            for q in getattr(g,'geoms',[g]):
                if q.geom_type=='LineString': q=q.buffer(1.1,cap_style=2)
                if q.geom_type=='Polygon' and q.area>12: O['pr'].append(ring(shapely.geometry.polygon.orient(q).simplify(.3).exterior))
        elif c=='city_wall' and k=='pollenca':
            g=geo(r)
            if g.distance(L)<420:
                for q in getattr(g,'geoms',[g]):
                    if q.geom_type=='Polygon': q=q.exterior
                    if q.geom_type=='LineString': O['cw'].append([int(round(v*10)) for v in shapely.get_coordinates(q.simplify(.4)).ravel()])
    if k=='formentor':
        z=shapely.box(2370,2500,2575,2735)
        for r in T['seg2']:
            if r.get('class') in('footway','path','steps','pedestrian'):
                g=geo(r)
                if z.contains(g) and g.length>3: O['ft'].append([1 if r['class']=='steps' else 0]+[int(round(v*10)) for v in shapely.get_coordinates(g.simplify(.4)).ravel()])
    if k in('formentor','pollenca'):                                       # vorera real de la mar, platges i estanys
        x0,y1,st,nx,ny=m['x0'],m['y1'],m['st'],m['nx'],m['ny'];S=3;im=Image.new('L',(nx*S,ny*S),0);dr=ImageDraw.Draw(im);px=lambda q:[((x-x0)/st*S+S/2,(y1-y)/st*S+S/2) for x,y in q.coords]
        poly=lambda d,q,v:d.polygon(q,fill=v) if len(q)>2 else None
        bb=shapely.box(x0-50,y1-ny*st-50,x0+nx*st+50,y1+50);sand=Image.new('L',(nx,ny),0);ds=ImageDraw.Draw(sand)
        for r in T['land']:
            if r['class'] in('land','island'):
                g=geo(r).intersection(bb)
                for q in getattr(g,'geoms',[g]):
                    if q.geom_type=='Polygon': poly(dr,px(q.exterior),1);[poly(dr,px(i),0) for i in q.interiors]
        for r in T['water']:
            if r['class'] in('river','lagoon','canal','water','lake','pond','basin') or r.get('subtype') in('river','lagoon','canal'):
                g=geo(r).intersection(bb)
                for q in getattr(g,'geoms',[g]):
                    if q.geom_type=='Polygon' and q.area>150: poly(dr,px(q.exterior),0)
        for r in T['land']:
            if r['class']=='beach':
                g=geo(r).intersection(bb)
                for q in getattr(g,'geoms',[g]):
                    if q.geom_type=='Polygon': poly(ds,[((x-x0)/st,(y1-y)/st) for x,y in q.exterior.coords],1)
        A=np.asarray(im)>0
        if k=='formentor': A[:, int((1900-x0)/st*S):]=True                 # el cap ja té els seus penya-segats
        sd=(distance_transform_edt(A)-distance_transform_edt(~A))*st/S;sd=sd[1::S,1::S];cs=np.clip(np.round(sd*2),-127,127).astype(np.int8)
        sn=np.asarray(sand)>0;ras[(ras==0)&sn&(sd>-3)]=10;ras[sd<-1]=9;O['cs']=1
        print('  mar',(sd<0).mean().round(3),'arena',int(sn.sum())*st*st,'m2')
    X.update(O);j=json.dumps(X,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
    z=gzip.compress(struct.pack('<I',len(j))+j+ras.tobytes()+(cs.tobytes() if O.get('cs') else b''),9,mtime=0);open(f,'wb').write(z)
    print(k,len(z)//1024,'KB',{a:len(v) if isinstance(v,list) else v for a,v in O.items()},[(q['k'],q['f'],len(q['p'])//2) for q in O['pb']])
