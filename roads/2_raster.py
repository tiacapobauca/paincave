import rasterio,numpy as np,os
from rasterio.windows import from_bounds
from rasterio.merge import merge
os.environ.update(CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIRANGE='SINGLE_GET')
BB=(2.55,39.66,3.35,40.0-1e-9)
d=[rasterio.open(f'Copernicus_DSM_COG_10_N39_00_E00{e}_00_DEM.tif') for e in(2,3)]
a,tr=merge(d,bounds=BB); np.savez('dem.npz',a=a[0],t=np.array(tr)[:6]); print(a.shape,a.max(),tr)
B='/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E0%02d_Map.tif'
L=[];
for e in(0,3): 
    f=rasterio.open(B%e); b=(max(BB[0],e),BB[1],min(BB[2],e+3),BB[3]); w=from_bounds(*b,f.transform).round_offsets().round_lengths(); L.append(f.read(1,window=w)); 
    if e==0: T=f.window_transform(w)
m=np.hstack(L); np.savez('cov.npz',a=m,t=np.array(T)[:6]); print(m.shape,np.unique(m,return_counts=True))
B='/vsicurl/https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/N39/ESA_WorldCover_10m_2021_v200_N39E00%d_S2RGBNIR.tif'
L=[]
for e in(2,3):
    f=rasterio.open(B%e); b=(max(BB[0],e),BB[1],min(BB[2],e+1),BB[3]); w=from_bounds(*b,f.transform).round_offsets().round_lengths(); L.append(f.read([1,2,3,4],window=w))
    if e==2: T=f.window_transform(w)
m=np.concatenate(L,2); np.savez('s2.npz',a=m,t=np.array(T)[:6]); print(m.shape,m.dtype,[np.percentile(m[i],[2,50,98]) for i in range(4)])
from PIL import Image
im=np.clip(np.sqrt(np.clip(m[:3].transpose(1,2,0)/2500.,0,1))*255,0,255).astype('u1'); Image.fromarray(im).resize((im.shape[1]//6,im.shape[0]//6)).save('s2.jpg')
