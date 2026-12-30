# Prova sul passato

Periodo: 2026-11-01 - 2026-12-28. Stazioni entro 90 km da Cortina: 232 (Bolzano 199, Austria 33).
Errore medio (MAE): quanto sbaglia in media. Bias: + vuol dire che prevede troppo, - troppo poco.

Temperatura già portata alla quota vera della stazione (0,65 °C ogni 100 m), come nell'app.

## Tutto il periodo

**Temperatura (°C), oggi-domani (6-24 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| ecmwf_aifs | 2.90 | +0.46 | 24814 |
| media dei modelli | 2.92 | -0.07 | 24814 |
| gfs | 3.04 | -0.03 | 24814 |
| ecmwf_ifs | 3.11 | -0.64 | 24814 |

**Temperatura (°C), dopodomani (30-48 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| ecmwf_aifs | 2.98 | +0.29 | 24612 |
| media dei modelli | 3.00 | -0.20 | 24612 |
| gfs | 3.12 | -0.15 | 24612 |
| ecmwf_ifs | 3.22 | -0.72 | 24612 |

**Vento medio (km/h), oggi-domani (6-24 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| media dei modelli | 4.60 | -2.28 | 23165 |
| ecmwf_ifs | 4.76 | -3.36 | 23165 |
| ecmwf_aifs | 4.76 | -3.69 | 23165 |
| gfs | 5.40 | +0.21 | 23165 |

**Vento medio (km/h), dopodomani (30-48 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| media dei modelli | 4.57 | -2.30 | 22978 |
| ecmwf_aifs | 4.68 | -3.64 | 22978 |
| ecmwf_ifs | 4.74 | -3.38 | 22978 |
| gfs | 5.36 | +0.13 | 22978 |

**Pioggia/neve in 6 ore (mm), oggi-domani (6-24 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| ecmwf_ifs | 0.50 | +0.16 | 18388 |
| gfs | 0.59 | +0.29 | 18388 |
| media dei modelli | 284.22 | +284.22 | 18388 |
| ecmwf_aifs | 852.22 | +852.21 | 18388 |

**Pioggia/neve in 6 ore (mm), dopodomani (30-48 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| gfs | 0.59 | +0.06 | 18313 |
| ecmwf_ifs | 0.61 | +0.14 | 18313 |
| media dei modelli | 288.48 | +288.48 | 18313 |
| ecmwf_aifs | 865.24 | +865.24 | 18313 |

## Prova onesta: dicembre (il modello Enrosadira ha imparato solo da novembre)

**Temperatura (°C), oggi-domani (6-24 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| Enrosadira (allenato su novembre) | 2.37 | -0.08 | 12232 |
| ecmwf_aifs | 3.40 | +0.40 | 12232 |
| media dei modelli | 3.43 | -0.12 | 12232 |
| gfs | 3.54 | -0.13 | 12232 |
| ecmwf_ifs | 3.60 | -0.62 | 12232 |

**Temperatura (°C), dopodomani (30-48 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| Enrosadira (allenato su novembre) | 2.40 | -0.13 | 12560 |
| ecmwf_aifs | 3.47 | +0.20 | 12560 |
| media dei modelli | 3.50 | -0.27 | 12560 |
| gfs | 3.62 | -0.31 | 12560 |
| ecmwf_ifs | 3.69 | -0.70 | 12560 |

**Vento medio (km/h), oggi-domani (6-24 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| Enrosadira (allenato su novembre) | 3.60 | -0.10 | 11419 |
| media dei modelli | 4.73 | -2.26 | 11419 |
| ecmwf_ifs | 4.93 | -3.36 | 11419 |
| ecmwf_aifs | 4.96 | -3.95 | 11419 |
| gfs | 5.64 | +0.54 | 11419 |

**Vento medio (km/h), dopodomani (30-48 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| Enrosadira (allenato su novembre) | 3.59 | -0.12 | 11726 |
| media dei modelli | 4.72 | -2.29 | 11726 |
| ecmwf_aifs | 4.87 | -3.90 | 11726 |
| ecmwf_ifs | 4.92 | -3.36 | 11726 |
| gfs | 5.61 | +0.40 | 11726 |

**Pioggia/neve in 6 ore (mm), oggi-domani (6-24 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| ecmwf_ifs | 0.65 | +0.15 | 9145 |
| gfs | 0.77 | +0.43 | 9145 |
| media dei modelli | 366.00 | +366.00 | 9145 |
| Enrosadira (allenato su novembre) | 366.00 | +366.00 | 9145 |
| ecmwf_aifs | 1097.42 | +1097.42 | 9145 |

**Pioggia/neve in 6 ore (mm), dopodomani (30-48 h)**

| modello | MAE | bias | campioni |
|---|---|---|---|
| gfs | 0.73 | +0.08 | 9307 |
| ecmwf_ifs | 0.77 | +0.02 | 9307 |
| media dei modelli | 345.56 | +345.56 | 9307 |
| Enrosadira (allenato su novembre) | 345.56 | +345.56 | 9307 |
| ecmwf_aifs | 1036.59 | +1036.59 | 9307 |

## Stazioni (temperatura, errore medio)

- Braies Alpe Cavallo (2340 m, 15 km): gfs 5.6° (bias -5.6), ecmwf_ifs 5.5° (bias -5.4), ecmwf_aifs 4.0° (bias -4.0)
- Badia Piz La Ila (2050 m, 18 km): gfs 4.0° (bias -3.8), ecmwf_ifs 3.5° (bias -3.4), ecmwf_aifs 2.7° (bias -2.6)
- Dobbiaco Cima Piatta Alta (2906 m, 18 km): gfs 5.3° (bias -5.0), ecmwf_ifs 5.7° (bias -5.5), ecmwf_aifs 4.5° (bias -4.4)
- S. Vito di Braies (1350 m, 19 km): gfs 2.2° (bias +1.1), ecmwf_ifs 2.2° (bias +0.7), ecmwf_aifs 2.3° (bias +2.0)
- Corvara (1530 m, 20 km): gfs 1.8° (bias +0.5), ecmwf_ifs 2.1° (bias +0.9), ecmwf_aifs 2.1° (bias +1.6)
- Dobbiaco (1219 m, 22 km): gfs 2.6° (bias +1.7), ecmwf_ifs 2.6° (bias +1.3), ecmwf_aifs 2.8° (bias +2.5)
- Sesto Prati di Croda Rossa (1910 m, 23 km): gfs 3.5° (bias -2.8), ecmwf_ifs 4.2° (bias -3.7), ecmwf_aifs 2.6° (bias -2.3)
- Monguelfo (1131 m, 23 km): gfs 3.0° (bias +2.1), ecmwf_ifs 2.9° (bias +1.7), ecmwf_aifs 3.3° (bias +3.0)
- Badia Cima Pisciadù (2985 m, 24 km): gfs 5.9° (bias -5.7), ecmwf_ifs 5.3° (bias -5.2), ecmwf_aifs 4.8° (bias -4.6)
- S. Martino in Badia (1150 m, 24 km): gfs 2.5° (bias +1.9), ecmwf_ifs 2.5° (bias +1.7), ecmwf_aifs 3.1° (bias +2.9)
- Sesto (1322 m, 24 km): gfs 3.0° (bias +2.4), ecmwf_ifs 2.7° (bias +1.7), ecmwf_aifs 3.3° (bias +3.0)
- Longiarù Passo Poma (2297 m, 27 km): gfs 4.6° (bias -4.5), ecmwf_ifs 4.6° (bias -4.5), ecmwf_aifs 3.6° (bias -3.5)
- Selva di V. Gardena (1594 m, 28 km): gfs 2.0° (bias -0.8), ecmwf_ifs 1.8° (bias -0.6), ecmwf_aifs 1.2° (bias +0.2)
- Sillian (1081 m, 32 km): gfs 2.8° (bias +1.3), ecmwf_ifs 2.9° (bias +0.9), ecmwf_aifs 2.7° (bias +2.2)
- Sillian (1081 m, 32 km): gfs 2.8° (bias +1.3), ecmwf_ifs 2.9° (bias +0.9), ecmwf_aifs 2.7° (bias +2.2)
- Brunico (828 m, 33 km): gfs 3.3° (bias +2.6), ecmwf_ifs 3.3° (bias +2.1), ecmwf_aifs 3.8° (bias +3.5)
- Casies Malga Pfinn (2152 m, 34 km): gfs 4.0° (bias -3.8), ecmwf_ifs 4.1° (bias -3.9), ecmwf_aifs 3.2° (bias -3.1)
- Alpe di Siusi Zallinger (2055 m, 34 km): gfs 4.1° (bias -3.9), ecmwf_ifs 3.9° (bias -3.8), ecmwf_aifs 3.2° (bias -3.1)
- S. Maddalena in Casies (1412 m, 34 km): gfs 1.8° (bias +0.4), ecmwf_ifs 1.8° (bias +0.3), ecmwf_aifs 1.6° (bias +1.1)
- Casies Cima Regola (2747 m, 35 km): gfs 5.2° (bias -5.1), ecmwf_ifs 5.3° (bias -5.2), ecmwf_aifs 4.5° (bias -4.5)
- Plose (2472 m, 35 km): gfs 4.6° (bias -4.3), ecmwf_ifs 4.9° (bias -4.7), ecmwf_aifs 3.6° (bias -3.4)
- Funes (1327 m, 36 km): gfs 2.2° (bias -1.4), ecmwf_ifs 2.5° (bias -1.8), ecmwf_aifs 1.5° (bias -0.7)
- Anterselva di Sopra (1320 m, 37 km): gfs 1.9° (bias +0.5), ecmwf_ifs 2.0° (bias +0.1), ecmwf_aifs 1.8° (bias +1.1)
- Terento (1349 m, 42 km): gfs 2.2° (bias -1.3), ecmwf_ifs 2.5° (bias -1.7), ecmwf_aifs 1.6° (bias -0.5)
- Vandoies (746 m, 42 km): gfs 3.9° (bias +3.5), ecmwf_ifs 3.8° (bias +3.0), ecmwf_aifs 4.5° (bias +4.3)
- Rein i.T. Tristenboden (2450 m, 42 km): gfs 3.5° (bias -3.3), ecmwf_ifs 3.6° (bias -3.5), ecmwf_aifs 2.9° (bias -2.8)
- Campo Tures Molini (851 m, 43 km): gfs 3.6° (bias +2.7), ecmwf_ifs 3.5° (bias +2.2), ecmwf_aifs 3.9° (bias +3.3)
- Bressanone (585 m, 43 km): gfs 2.7° (bias +1.8), ecmwf_ifs 2.6° (bias +1.0), ecmwf_aifs 2.9° (bias +2.4)
- Passo di Costalunga (1715 m, 43 km): gfs 2.4° (bias -2.1), ecmwf_ifs 2.4° (bias -2.2), ecmwf_aifs 1.7° (bias -1.5)
- Selva dei Molini (1141 m, 44 km): gfs 3.1° (bias +2.4), ecmwf_ifs 3.0° (bias +2.0), ecmwf_aifs 3.3° (bias +3.0)
- Riva di Tures (1562 m, 45 km): gfs 2.2° (bias +1.0), ecmwf_ifs 2.1° (bias +0.7), ecmwf_aifs 2.2° (bias +1.5)
- St.Jakob im Defereggental (1383 m, 45 km): gfs 3.5° (bias +2.8), ecmwf_ifs 3.5° (bias +2.7), ecmwf_aifs 3.8° (bias +3.4)
- St. Jakob im Defereggental (1383 m, 45 km): gfs 3.5° (bias +2.8), ecmwf_ifs 3.5° (bias +2.7), ecmwf_aifs 3.8° (bias +3.4)
- Barbiano Colma (490 m, 47 km): gfs 2.6° (bias +2.3), ecmwf_ifs 2.6° (bias +1.7), ecmwf_aifs 2.9° (bias +2.7)
- Fie' allo Sciliar (840 m, 48 km): gfs 1.5° (bias -0.2), ecmwf_ifs 1.9° (bias -0.6), ecmwf_aifs 1.4° (bias +0.3)
- Nova Levante (1128 m, 48 km): gfs 1.9° (bias +1.4), ecmwf_ifs 2.3° (bias +1.4), ecmwf_aifs 2.1° (bias +2.0)
- Rio Bianco Malga Fadner (2155 m, 48 km): gfs 4.0° (bias -4.0), ecmwf_ifs 4.3° (bias -4.3), ecmwf_aifs 3.4° (bias -3.4)
- Nova Ponente Obereggen (2125 m, 49 km): gfs 4.5° (bias -4.4), ecmwf_ifs 4.3° (bias -4.3), ecmwf_aifs 3.9° (bias -3.8)
- Fundres (1168 m, 51 km): gfs 2.0° (bias +0.4), ecmwf_ifs 2.0° (bias +0.1), ecmwf_aifs 1.9° (bias +1.1)
- Renon Siffian (987 m, 51 km): gfs 1.6° (bias -0.4), ecmwf_ifs 2.1° (bias -1.1), ecmwf_aifs 1.4° (bias -0.1)
- Corno del Renon (2260 m, 52 km): gfs 4.7° (bias -4.4), ecmwf_ifs 5.4° (bias -5.2), ecmwf_aifs 4.4° (bias -4.1)
- Valles (1410 m, 52 km): gfs 1.8° (bias -1.1), ecmwf_ifs 2.1° (bias -1.6), ecmwf_aifs 1.3° (bias -0.4)
- Predoi Pizzo Lungo (3105 m, 53 km): gfs 3.4° (bias -3.2), ecmwf_ifs 3.4° (bias -3.3), ecmwf_aifs 3.1° (bias -2.9)
- Fortezza Le Cave (850 m, 54 km): gfs 2.6° (bias +0.8), ecmwf_ifs 2.9° (bias +0.1), ecmwf_aifs 2.5° (bias +1.3)
- Predoi Malga Merbe (2006 m, 55 km): gfs 2.3° (bias -1.9), ecmwf_ifs 2.5° (bias -2.1), ecmwf_aifs 2.0° (bias -1.6)
- Fundres Malga Stutzen (2050 m, 55 km): gfs 4.3° (bias -4.3), ecmwf_ifs 4.4° (bias -4.4), ecmwf_aifs 3.6° (bias -3.5)
- Predoi (1450 m, 55 km): gfs 2.9° (bias +1.8), ecmwf_ifs 2.8° (bias +1.5), ecmwf_aifs 2.9° (bias +2.1)
- Fundres Punta di Dan (2808 m, 56 km): gfs 5.2° (bias -5.1), ecmwf_ifs 5.2° (bias -5.2), ecmwf_aifs 4.4° (bias -4.4)
- Nova Ponente (1470 m, 56 km): gfs 2.6° (bias -2.3), ecmwf_ifs 3.0° (bias -2.7), ecmwf_aifs 2.2° (bias -1.9)
- Virgen (1212 m, 57 km): gfs 2.2° (bias +0.9), ecmwf_ifs 2.2° (bias +0.5), ecmwf_aifs 2.3° (bias +1.5)
- Pennes Val Tramin (2100 m, 58 km): gfs 3.3° (bias -3.0), ecmwf_ifs 4.0° (bias -3.9), ecmwf_aifs 3.0° (bias -2.7)
- Lienz (661 m, 60 km): gfs 4.0° (bias +3.4), ecmwf_ifs 3.5° (bias +2.4), ecmwf_aifs 4.1° (bias +3.8)
- Lienz (661 m, 60 km): gfs 4.0° (bias +3.4), ecmwf_ifs 3.5° (bias +2.4), ecmwf_aifs 4.1° (bias +3.8)
- Kornat (990 m, 60 km): gfs 1.9° (bias +0.3), ecmwf_ifs 2.7° (bias -1.2), ecmwf_aifs 1.7° (bias +0.6)
- Pennes (1453 m, 61 km): gfs 2.5° (bias +0.9), ecmwf_ifs 2.5° (bias -0.1), ecmwf_aifs 2.4° (bias +1.0)
- Sarentino (970 m, 61 km): gfs 1.6° (bias +0.6), ecmwf_ifs 1.8° (bias -0.5), ecmwf_aifs 1.5° (bias +0.6)
- San Genesio (970 m, 61 km): gfs 1.3° (bias +0.0), ecmwf_ifs 2.0° (bias -1.2), ecmwf_aifs 1.4° (bias +0.1)
- Redagno (1551 m, 61 km): gfs 3.1° (bias -3.0), ecmwf_ifs 3.4° (bias -3.2), ecmwf_aifs 2.7° (bias -2.5)
- Bolzano (245 m, 63 km): gfs 3.1° (bias +2.5), ecmwf_ifs 2.6° (bias +1.1), ecmwf_aifs 3.0° (bias +2.5)
- Val di Vizze San Giacomo (1440 m, 63 km): gfs 3.7° (bias +2.7), ecmwf_ifs 3.7° (bias +2.7), ecmwf_aifs 4.2° (bias +3.7)
- Bronzolo (226 m, 65 km): gfs 3.1° (bias +2.8), ecmwf_ifs 2.6° (bias +1.9), ecmwf_aifs 3.3° (bias +3.1)
- Kals (1352 m, 65 km): gfs 2.0° (bias +0.4), ecmwf_ifs 2.1° (bias +0.2), ecmwf_aifs 2.2° (bias +1.0)
- Kals (1352 m, 65 km): gfs 2.0° (bias +0.4), ecmwf_ifs 2.1° (bias +0.2), ecmwf_aifs 2.2° (bias +1.0)
- Vipiteno (943 m, 66 km): gfs 3.1° (bias +1.9), ecmwf_ifs 2.9° (bias +1.2), ecmwf_aifs 3.2° (bias +2.5)
- Ora (250 m, 67 km): gfs 2.9° (bias +2.5), ecmwf_ifs 2.6° (bias +1.9), ecmwf_aifs 3.1° (bias +3.0)
- Laimburg (224 m, 67 km): gfs 4.2° (bias +4.0), ecmwf_ifs 3.4° (bias +3.0), ecmwf_aifs 4.4° (bias +4.3)
- Caldaro Pianizza di Sopra (495 m, 68 km): gfs 1.6° (bias -0.0), ecmwf_ifs 2.5° (bias -1.4), ecmwf_aifs 1.9° (bias +0.1)
- Kötschach-Mauthen (705 m, 68 km): gfs 3.3° (bias +2.8), ecmwf_ifs 2.8° (bias +1.4), ecmwf_aifs 3.6° (bias +3.4)
- Brenner (1412 m, 70 km): gfs 1.5° (bias -0.5), ecmwf_ifs 1.5° (bias -0.3), ecmwf_aifs 1.4° (bias +0.9)
- Brenner (1412 m, 70 km): gfs 1.5° (bias -0.5), ecmwf_ifs 1.5° (bias -0.3), ecmwf_aifs 1.4° (bias +0.9)
- Cresta del Giovo (2145 m, 71 km): gfs 3.3° (bias -3.0), ecmwf_ifs 4.2° (bias -4.0), ecmwf_aifs 3.1° (bias -2.9)
- Macaion (1860 m, 71 km): gfs 4.3° (bias -4.2), ecmwf_ifs 5.8° (bias -5.7), ecmwf_aifs 4.4° (bias -4.3)
- Racines Malga Wasserfaller (1907 m, 72 km): gfs 2.3° (bias -1.9), ecmwf_ifs 3.2° (bias -3.1), ecmwf_aifs 2.2° (bias -1.9)
- Gargazzone (254 m, 72 km): gfs 4.8° (bias +4.6), ecmwf_ifs 3.6° (bias +3.2), ecmwf_aifs 4.6° (bias +4.4)
- Mayrhofen (640 m, 72 km): gfs 4.0° (bias +3.2), ecmwf_ifs 3.6° (bias +2.8), ecmwf_aifs 3.9° (bias +3.6)
- Hintertux (1505 m, 72 km): gfs 1.9° (bias -0.6), ecmwf_ifs 1.9° (bias -0.7), ecmwf_aifs 1.8° (bias +0.1)
- Mayrhofen (640 m, 72 km): gfs 5.1° (bias +4.2), ecmwf_ifs 4.7° (bias +3.9), ecmwf_aifs 5.0° (bias +4.6)
- Ladurns (1960 m, 73 km): gfs 2.6° (bias -2.2), ecmwf_ifs 3.3° (bias -3.2), ecmwf_aifs 2.1° (bias -1.8)
- S. Martino in Passiria (588 m, 74 km): gfs 3.1° (bias +2.4), ecmwf_ifs 2.7° (bias +1.4), ecmwf_aifs 2.8° (bias +2.3)
- Fleres (1154 m, 74 km): gfs 3.1° (bias +2.5), ecmwf_ifs 2.6° (bias +1.6), ecmwf_aifs 3.3° (bias +3.1)
- Schmirn (1464 m, 74 km): gfs 1.9° (bias +0.7), ecmwf_ifs 1.9° (bias +0.8), ecmwf_aifs 2.3° (bias +1.8)
- Ridanna (1364 m, 75 km): gfs 1.6° (bias +0.8), ecmwf_ifs 1.6° (bias -0.4), ecmwf_aifs 1.5° (bias +1.1)
- Döllach (1071 m, 75 km): gfs 2.1° (bias +0.4), ecmwf_ifs 2.2° (bias -0.3), ecmwf_aifs 2.2° (bias +0.9)
- Döllach (1071 m, 75 km): gfs 2.1° (bias +0.4), ecmwf_ifs 2.2° (bias -0.3), ecmwf_aifs 2.2° (bias +0.9)
- Dellach (628 m, 76 km): gfs 3.9° (bias +3.4), ecmwf_ifs 3.4° (bias +2.2), ecmwf_aifs 4.2° (bias +4.0)
- Rudolfshütte (2317 m, 76 km): gfs 2.9° (bias -2.6), ecmwf_ifs 3.3° (bias -3.1), ecmwf_aifs 2.6° (bias -2.4)
- Rudolfshütte (2317 m, 76 km): gfs 2.9° (bias -2.6), ecmwf_ifs 3.3° (bias -3.1), ecmwf_aifs 2.6° (bias -2.4)
- Dellach (628 m, 76 km): gfs 3.9° (bias +3.4), ecmwf_ifs 3.4° (bias +2.2), ecmwf_aifs 4.2° (bias +4.0)
- Krimml (1009 m, 77 km): gfs 3.3° (bias +2.5), ecmwf_ifs 2.8° (bias +1.9), ecmwf_aifs 2.8° (bias +2.4)
- Krimml (1009 m, 77 km): gfs 3.3° (bias +2.5), ecmwf_ifs 2.8° (bias +1.9), ecmwf_aifs 2.8° (bias +2.4)
- Merano (330 m, 78 km): gfs 4.1° (bias +3.5), ecmwf_ifs 3.5° (bias +2.4), ecmwf_aifs 3.7° (bias +3.2)
- Salorno (212 m, 80 km): gfs 3.1° (bias +2.2), ecmwf_ifs 3.0° (bias +1.6), ecmwf_aifs 3.5° (bias +3.0)
- Plata in Passiria (1145 m, 80 km): gfs 2.1° (bias +0.8), ecmwf_ifs 2.3° (bias -0.3), ecmwf_aifs 1.9° (bias +0.6)
- Steinach am Brenner (1036 m, 80 km): gfs 2.2° (bias +0.3), ecmwf_ifs 2.3° (bias +0.3), ecmwf_aifs 2.4° (bias +1.6)
- Steinach/Tirol (1036 m, 80 km): gfs 2.5° (bias +0.7), ecmwf_ifs 2.4° (bias +1.0), ecmwf_aifs 2.8° (bias +2.2)
- Monte Scabro di Plan (2926 m, 84 km): gfs 3.8° (bias -3.5), ecmwf_ifs 4.8° (bias -4.7), ecmwf_aifs 4.0° (bias -3.9)
- Prati di Plan (2015 m, 84 km): gfs 2.8° (bias -2.7), ecmwf_ifs 3.9° (bias -3.9), ecmwf_aifs 3.2° (bias -3.1)
- Plan (1640 m, 85 km): gfs 2.0° (bias +1.0), ecmwf_ifs 1.6° (bias -0.2), ecmwf_aifs 1.6° (bias +0.6)
- Sonnblick (3109 m, 85 km): gfs 4.2° (bias -4.0), ecmwf_ifs 4.9° (bias -4.8), ecmwf_aifs 3.8° (bias -3.7)
- Sonnblick (3109 m, 85 km): gfs 4.2° (bias -4.0), ecmwf_ifs 4.9° (bias -4.8), ecmwf_aifs 3.8° (bias -3.7)
- Anticima Cima Libera (3399 m, 86 km): gfs 3.6° (bias -3.2), ecmwf_ifs 5.0° (bias -4.9), ecmwf_aifs 3.6° (bias -3.3)
- Alpe del Tumulo (2230 m, 86 km): gfs 2.9° (bias -2.7), ecmwf_ifs 4.3° (bias -4.2), ecmwf_aifs 3.1° (bias -3.0)
- Proves Alpe di Brez (2142 m, 87 km): gfs 4.3° (bias -4.2), ecmwf_ifs 5.1° (bias -5.0), ecmwf_aifs 4.6° (bias -4.5)
- Mittersill (783 m, 87 km): gfs 4.4° (bias +4.0), ecmwf_ifs 3.5° (bias +2.7), ecmwf_aifs 4.2° (bias +4.0)
- Mittersill (783 m, 87 km): gfs 4.4° (bias +4.0), ecmwf_ifs 3.5° (bias +2.7), ecmwf_aifs 4.2° (bias +4.0)
- Kolm-Saigurn (1626 m, 87 km): gfs 2.8° (bias -2.3), ecmwf_ifs 3.5° (bias -3.1), ecmwf_aifs 2.4° (bias -2.0)
- Naturno (541 m, 88 km): gfs 5.1° (bias +4.5), ecmwf_ifs 4.5° (bias +3.5), ecmwf_aifs 4.6° (bias +4.0)
- S. Valburga (1142 m, 88 km): gfs 1.8° (bias +0.6), ecmwf_ifs 2.2° (bias -0.3), ecmwf_aifs 1.6° (bias +0.2)
- Neustift/Milders (1007 m, 90 km): gfs 2.7° (bias +1.9), ecmwf_ifs 2.3° (bias +0.9), ecmwf_aifs 2.6° (bias +2.4)
