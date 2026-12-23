"""Baixa del mapa (Overture/OSM) els elements de vora cada carretera: python3 6_mapa.py infra|land|use|places|seg|water"""
import sys
exec(open('1_descarrega.py').read().rsplit("get('transp",1)[0])
import json
R=json.load(open('paths.json')); xs=[p[0] for P in R.values() for p in P]; ys=[p[1] for P in R.values() for p in P]
bx=(min(xs)-.03,min(ys)-.03,max(xs)+.03,max(ys)+.03)
k=sys.argv[1]
if k=='infra': get('base','infrastructure',['id','geometry','subtype','class','names','height','surface','source_tags'],'infra.parquet',box=bx)
if k=='land': get('base','land',['id','geometry','subtype','class','names','elevation'],'land.parquet',box=bx)
if k=='use': get('base','land_use',['id','geometry','subtype','class','names'],'use.parquet',box=bx)
if k=='places': get('places','place',['id','geometry','names','taxonomy','confidence'],'places.parquet',box=bx)
if k=='seg': get('transportation','segment',['id','geometry','class','subclass','names','width_rules','road_surface','connectors','road_flags'],'seg2.parquet',box=bx)
if k=='water': get('base','water',['id','geometry','subtype','class','names'],'water.parquet',box=bx)
