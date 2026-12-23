exec(open('1_descarrega.py').read().rsplit("get('transp",1)[0])
import json
R=json.load(open('paths.json'))
xs=[p[0] for P in R.values() for p in P]; ys=[p[1] for P in R.values() for p in P]
get('buildings','building',['geometry','height','num_floors','class','names'],'bld.parquet',box=(min(xs)-.005,min(ys)-.005,max(xs)+.005,max(ys)+.005))
