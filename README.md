# enrosadira-dati

Dati meteo per l'app **Enrosadira** (© Cristian Bigontina), presi direttamente dai servizi meteo che li pubblicano come dati aperti:

- **Deutscher Wetterdienst**: ICON-D2 (2,2 km, 48 ore) e ICON-EU (6,5 km, 120 ore). Licenza CC BY 4.0.
- **ECMWF**: IFS 0,1° (circa 9 km, 144 ore). Licenza CC BY 4.0.

Ogni 3 ore GitHub scarica solo i campi che servono all'app, solo per le Dolomiti e le Alpi orientali (più le nuvole fino a 500 km per i colori del cielo), e pubblica file piccoli su GitHub Pages:
`https://enrosadira-app.github.io/enrosadira-dati/`

- `stato.json`: quando è stato aggiornato ogni modello ed eventuali errori.
- `<modello>/meta.json`, `punti.bin`, `strada.bin`, `quota.bin`: i dati.
- `confronto.json`: confronto quotidiano con Open-Meteo, solo durante la prova.
- `lettore.js`: il pezzo di codice che l'app userà per leggerli.

Se un modello non si aggiorna, resta pubblicato il giro precedente.

## Prova sul passato

`Actions -> Prova sul passato -> Run workflow` (si lancia solo a mano). Scarica le previsioni vecchie che hanno un archivio pubblico
(NOAA GFS, dominio pubblico; ECMWF IFS e AIFS, CC BY 4.0) e le misure vere delle stazioni entro 90 km da Cortina
(Provincia autonoma di Bolzano, CC0; GeoSphere Austria, CC BY 4.0). Allena il modello Enrosadira su novembre e lo misura su dicembre.
I risultati finiscono nella cartella `passato/`: `riassunto.md` da leggere, `risultati.json`, `coppie.csv.gz` (tutte le coppie previsione-misura).
