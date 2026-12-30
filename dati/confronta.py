#!/usr/bin/env python3
"""Confronto onesto: per alcuni posti, i nostri dati contro Open-Meteo con lo stesso modello.
Solo per la fase di prova (Open-Meteo è gratis per uso non commerciale). Scrive sito/confronto.json."""
import json, os, sys, time, math
import numpy as np, requests
sys.path.insert(0, os.path.dirname(__file__))
from config import CONFRONTO, MODELLI

OM = {'icon_d2': 'icon_d2', 'icon_eu': 'icon_eu', 'ecmwf_ifs': 'ecmwf_ifs'}
VAR = ['temperature_2m', 'dew_point_2m', 'relative_humidity_2m', 'precipitation', 'cloud_cover', 'cloud_cover_low', 'cloud_cover_mid',
       'cloud_cover_high', 'wind_speed_10m', 'wind_gusts_10m', 'relative_humidity_850hPa', 'relative_humidity_700hPa', 'temperature_850hPa',
       'freezing_level_height', 'cape', 'weather_code']


def serie(out, nome, la, lo):
    d = os.path.join(out, nome)
    M = json.load(open(os.path.join(d, 'meta.json')))
    p = M['punti']; nt = len(M['tempi']); nv = len(p['vars'])
    i = round((la - p['lat0']) / p['dlat']); j = round((lo - p['lon0']) / p['dlon'])
    if not (0 <= i < p['ny'] and 0 <= j < p['nx']):
        return None, M
    A = np.memmap(os.path.join(d, 'punti.bin'), np.int16, 'r', shape=(p['ny'], p['nx'], nv, nt))[i, j].astype(np.float32)
    A[A == p['mancante']] = np.nan
    return {v: A[k] / p['scale'][k] for k, v in enumerate(p['vars'])}, M


def main(out='sito'):
    f = os.path.join(out, 'confronto.json')
    storia = json.load(open(f)) if os.path.exists(f) else []
    oggi = dict(quando=int(time.time()), modelli={})
    for nome in MODELLI:
        if not os.path.exists(os.path.join(out, nome, 'meta.json')):
            continue
        risultati = {}
        for (posto, la, lo) in CONFRONTO:
            noi, M = serie(out, nome, la, lo)
            if noi is None:
                continue
            try:
                r = requests.get('https://api.open-meteo.com/v1/forecast', timeout=60, params=dict(
                    latitude=la, longitude=lo, hourly=','.join(VAR), models=OM[nome], timeformat='unixtime', elevation='nan', forecast_days=3)).json()
            except Exception as e:
                print('confronto', nome, posto, e); continue
            T = r.get('hourly', {}).get('time', [])
            idx = {t: k for k, t in enumerate(M['tempi'])}
            for v in VAR:
                if v not in noi:
                    continue
                a, b = [], []
                for k, t in enumerate(T):
                    if t in idx and t > time.time() and t < time.time() + 48 * 3600:
                        x, y = noi[v][idx[t]], (r['hourly'].get(v) or [None] * len(T))[k]
                        if y is not None and not math.isnan(x):
                            a.append(x); b.append(y)
                if len(a) < 6:
                    continue
                a, b = np.array(a), np.array(b)
                if v == 'weather_code':
                    val = float(np.mean(a == b) * 100)  # % di ore uguali
                else:
                    val = float(np.mean(np.abs(a - b)))
                risultati.setdefault(v, []).append(round(val, 2))
        oggi['modelli'][nome] = {v: round(float(np.mean(x)), 2) for v, x in risultati.items()}
        oggi['modelli'][nome]['_corsa'] = M['corsa_iso']
    storia.append(oggi)
    json.dump(storia[-120:], open(f, 'w'), separators=(',', ':'))
    print(json.dumps(oggi, indent=1))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'sito')
