# Zone e campi scaricati. Tutto è aperto con licenza che permette anche l'uso commerciale:
# DWD (Deutscher Wetterdienst) CC BY 4.0, ECMWF CC BY 4.0.

# Zona "punti": tutte le variabili, per i posti dell'utente (Dolomiti, Alto Adige, Trentino, Veneto alto, Friuli ovest)
PUNTI = dict(s=45.40, n=47.60, w=10.40, e=13.80)
# Zona "strada": solo nuvole basse/medie/alte, per la strada del sole fino a 500 km (colori del cielo)
STRADA = dict(s=41.50, n=51.00, w=4.00, e=20.50)

# Variabili in uscita (nome come Open-Meteo, scala per salvarle come interi a 16 bit)
VARS = [
 ('cloud_cover', 1), ('cloud_cover_low', 1), ('cloud_cover_mid', 1), ('cloud_cover_high', 1),
 ('relative_humidity_850hPa', 1), ('relative_humidity_700hPa', 1), ('relative_humidity_500hPa', 1),
 ('precipitation', 10), ('snowfall', 10), ('weather_code', 1),
 ('temperature_2m', 10), ('dew_point_2m', 10), ('relative_humidity_2m', 1),
 ('wind_speed_10m', 10), ('wind_direction_10m', 1), ('wind_gusts_10m', 10),
 ('temperature_850hPa', 10), ('wind_speed_700hPa', 10), ('wind_direction_700hPa', 1),
 ('cape', 1), ('lightning_potential', 10), ('freezing_level_height', 1), ('snowfall_height', 1),
]
VSTRADA = ['cloud_cover_low', 'cloud_cover_mid', 'cloud_cover_high']

MODELLI = {
 # ICON-D2: 2,2 km, ogni 3 ore, 48 ore. Copre da 43,18° N: per la zona "strada" si salva un punto su due (circa 4 km).
 'icon_d2': dict(fonte='dwd', dom='icon-d2', ogni=3, ore=list(range(0, 49)), ritardo=1.2, passo_strada=2),
 # ICON-EU: 6,5 km, corse lunghe ogni 6 ore fino a 120 ore (orarie fino a 78, poi ogni 3)
 'icon_eu': dict(fonte='dwd', dom='icon-eu', ogni=6, ore=list(range(0, 79)) + list(range(81, 121, 3)), ritardo=3.0, passo_strada=1),
 # ECMWF IFS 0,1° (circa 9 km): corse 00 e 12, ogni 3 ore fino a 144
 'ecmwf_ifs': dict(fonte='ecmwf', ogni=12, ore=list(range(0, 145, 3)), ritardo=9.0, passo_strada=1),
}

# Nomi DWD (single-level) e livelli di pressione
DWD_SL = {'clct': 'CLCT', 'clcl': 'CLCL', 'clcm': 'CLCM', 'clch': 'CLCH', 'tot_prec': 'TOT_PREC', 'snow_gsp': 'SNOW_GSP', 'snow_con': 'SNOW_CON',
          'ww': 'WW', 't_2m': 'T_2M', 'td_2m': 'TD_2M', 'relhum_2m': 'RELHUM_2M', 'u_10m': 'U_10M', 'v_10m': 'V_10M', 'vmax_10m': 'VMAX_10M',
          'cape_ml': 'CAPE_ML', 'lpi': 'LPI', 'hzerocl': 'HZEROCL', 'snowlmt': 'SNOWLMT'}
DWD_PL = [('RELHUM', 850), ('RELHUM', 700), ('RELHUM', 500), ('T', 850), ('U', 700), ('V', 700)]
EC_SFC = ['tcc', 'lcc', 'mcc', 'hcc', 'tp', 'sf', '2t', '2d', '10u', '10v', '10fg', 'mucape', 'ptype']
EC_PL = [('r', 850), ('r', 700), ('r', 500), ('t', 850), ('u', 700), ('v', 700)]

# Posti per il confronto quotidiano con Open-Meteo (stessi modelli)
CONFRONTO = [('Cortina centro', 46.5405, 12.1357), ('Acquabona', 46.5170, 12.1520), ('Passo Giau', 46.4830, 12.0540),
             ('Misurina', 46.5810, 12.2530), ('Bolzano', 46.4980, 11.3550)]
