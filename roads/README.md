# Carreteres reals de Mallorca

Programes que van generar `assets/roads/*` i la taula `MCA_ROADS` d'`index.html`. No calen per fer servir l'app.
S'executen en ordre des d'aquesta carpeta (necessiten `pyarrow numpy scipy rasterio shapely pillow` i, al costat, les dues
rajoles `Copernicus_DSM_COG_10_N39_00_E002/E003_00_DEM.tif` del Copernicus DEM GLO-30). `paths.json` és el traçat ja calculat de cada carretera.

| Dada | Font | Llicència |
|---|---|---|
| Traçat i edificis | OpenStreetMap, via Overture Maps (2026-12-16) | ODbL · © OpenStreetMap contributors |
| Altituds | Copernicus DEM GLO-30 (30 m) | © DLR / Airbus, proporcionat per la Unió Europea i l'ESA |
| Usos del sòl i color | ESA WorldCover 2021 v200 i compost Sentinel-2 | CC BY 4.0 · conté dades Copernicus Sentinel modificades |

Les altituds surten d'un model de satèl·lit suavitzat: el desnivell i el pendent s'assemblen molt als publicats, però l'altitud
exacta pot diferir (al coll dels Reis dóna uns 717 m i les guies en diuen 670–682). El de Caimari s'ha ajustat als 577 m publicats.
