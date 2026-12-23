import os,sys,time,pyarrow.dataset as ds,pyarrow.fs as fs,pyarrow.compute as pc,pyarrow.parquet as pq
import inspect
kw=dict(anonymous=True,region='us-west-2',**({'proxy_options':os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else {}))
if 'tls_ca_file_path' in (fs.S3FileSystem.__init__.__doc__ or '')+(fs.S3FileSystem.__doc__ or ''): kw['tls_ca_file_path']=os.environ.get('SSL_CERT_FILE','/etc/ssl/certs/ca-certificates.crt')
s=fs.S3FileSystem(**kw)
def get(theme,typ,cols,out,extra=None,box=(2.3,39.25,3.5,39.98)):
    t=time.time(); d=ds.dataset(f'overturemaps-us-west-2/release/2026-12-16.0/theme={theme}/type={typ}/',filesystem=s,format='parquet')
    b=pc.field('bbox','xmin'); f=(pc.field('bbox','xmin')<box[2])&(pc.field('bbox','xmax')>box[0])&(pc.field('bbox','ymin')<box[3])&(pc.field('bbox','ymax')>box[1])
    if extra is not None: f=f&extra
    tb=d.to_table(columns=cols,filter=f); pq.write_table(tb,out); print(out,tb.num_rows,round(time.time()-t))
get('transportation','segment',['id','names','class','geometry','connectors','routes','road_flags'],'seg.parquet',pc.field('subtype')=='road')
