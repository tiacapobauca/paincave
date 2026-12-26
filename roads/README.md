# Carreteres reals de Mallorca

Programes que van generar `assets/roads/*` i la taula `MCA_ROADS` d'`index.html`. No calen per fer servir l'app.
S'executen en ordre des d'aquesta carpeta (necessiten `pyarrow numpy scipy rasterio shapely pillow` i, al costat, les dues
rajoles `Copernicus_DSM_COG_10_N39_00_E002/E003_00_DEM.tif` del Copernicus DEM GLO-30). `paths.json` és el traçat ja calculat de cada carretera.

| Dada | Font | Llicència |
|---|---|---|
| Traçat i edificis | OpenStreetMap, via Overture Maps (2026-12-16) | ODbL · © OpenStreetMap contributors |
| Penyals, murs, carrers, arbres, conreus i cims (`*.x.bin`, programes 6 i 7) | OpenStreetMap, via Overture Maps (2026-12-16) | ODbL · © OpenStreetMap contributors |
| Altituds | Copernicus DEM GLO-30 (30 m) | © DLR / Airbus, proporcionat per la Unió Europea i l'ESA |
| Usos del sòl i color | ESA WorldCover 2021 v200 i compost Sentinel-2 | CC BY 4.0 · conté dades Copernicus Sentinel modificades |

Les altituds surten d'un model de satèl·lit suavitzat: el desnivell i el pendent s'assemblen molt als publicats, però l'altitud
exacta pot diferir (al coll dels Reis dóna uns 717 m i les guies en diuen 670–682). El de Caimari s'ha ajustat als 577 m publicats.

**Es Salt de la Bella Dona** (Caimari – Lluc, m 6.000–6.220) està dibuixat a mà a `geoPlaces` i `geoDrop` (`index.html`): la posició dels
penyals i del muret és d'OpenStreetMap, el desnivell del Copernicus DEM i l'aspecte de descripcions escrites. No s'ha fet servir cap foto ni Street View.

**Coll de sa Batalla i Lluc** (`8_llocs.py`, `geoLlocs` a `index.html`): plantes d'edificis, places i carrers d'OpenStreetMap. Les alçades, les façanes
i els jardins són una interpretació a partir de descripcions escrites (tres pisos, Porxets amb pilars i barana de fusta, abeurador en estrella de 1589,
façana de la basílica amb rosassa i rellotge). Ordre: `8_llocs.py ruta`, `7_elements.py lluc`, `8_llocs.py edificis`.

**Llocs de les altres quatre rutes** (`9_llocs.py`, `geoSites` a `index.html`): edificis, aparcaments, molls, platges, vorera de la mar, túnels i murada
d'Alcúdia d'OpenStreetMap; alçades, façanes, roques i colors són una interpretació. La forma des Colomer i l'altura de la roca del pas de sa Calobra són
aproximades (el model d'altituds no les recull). Ordre: `9_llocs.py ruta`, `7_elements.py calobra puigmajor formentor pollenca`, `9_llocs.py dades`.
