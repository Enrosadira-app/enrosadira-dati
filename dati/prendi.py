#!/usr/bin/env python3
"""Scarica i modelli meteo aperti (DWD ICON-D2, ICON-EU, ECMWF IFS 0,1°), ritaglia le zone dell'app
e scrive file binari piccoli da pubblicare su GitHub Pages.

Uso:  python dati/prendi.py --out sito [--solo icon_d2]
Ogni modello è indipendente: se uno fallisce, resta pubblicato il giro precedente (dalla cache di GitHub).
"""
import argparse, concurrent.futures as cf, datetime as dt, json, math, os, shutil, sys, tempfile, time, bz2
import numpy as np, requests, eccodes
sys.path.insert(0, os.path.dirname(__file__))
from config import PUNTI, STRADA, VARS, VSTRADA, MODELLI, DWD_SL, DWD_PL, EC_SFC, EC_PL

UTC = dt.timezone.utc
MISS16, MISS8 = -32768, 255
S = requests.Session()
S.headers['User-Agent'] = 'enrosadira-dati (github.com/Enrosadira-app/enrosadira-dati)'
LOG = []


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def scarica(url, rng=None, tentativi=4):
    """Scarica un file (o un pezzo). None se non esiste (404)."""
    for k in range(tentativi):
        try:
            h = {'Range': 'bytes=%d-%d' % rng} if rng else {}
            r = S.get(url, headers=h, timeout=90)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            b = r.content
            if url.endswith('.bz2'):
                b = bz2.decompress(b)
            return b
        except Exception as e:
            if k == tentativi - 1:
                log('ERRORE', url, e)
                return None
            time.sleep(2 + 4 * k)


def esiste(url):
    try:
        r = S.head(url, timeout=30, allow_redirects=True)
        return r.status_code == 200
    except Exception:
        return False


# ---------- lettura GRIB ----------
def leggi_grib(buf):
    """Restituisce una lista di campi: dict(param, level, grid, a) con a[lat crescente, lon crescente]."""
    out = []
    with tempfile.NamedTemporaryFile(suffix='.grib2') as f:
        f.write(buf); f.flush()
        with open(f.name, 'rb') as fh:
            while True:
                gid = eccodes.codes_grib_new_from_file(fh)
                if gid is None:
                    break
                try:
                    if eccodes.codes_get(gid, 'gridType') != 'regular_ll':
                        raise ValueError('griglia non regolare: ' + eccodes.codes_get(gid, 'gridType'))
                    ni, nj = eccodes.codes_get(gid, 'Ni'), eccodes.codes_get(gid, 'Nj')
                    la1 = eccodes.codes_get(gid, 'latitudeOfFirstGridPointInDegrees')
                    la2 = eccodes.codes_get(gid, 'latitudeOfLastGridPointInDegrees')
                    lo1 = eccodes.codes_get(gid, 'longitudeOfFirstGridPointInDegrees')
                    dlo = eccodes.codes_get(gid, 'iDirectionIncrementInDegrees')
                    dla = eccodes.codes_get(gid, 'jDirectionIncrementInDegrees')
                    jpos = eccodes.codes_get(gid, 'jScansPositively')
                    v = eccodes.codes_get_values(gid).astype(np.float32)
                    if eccodes.codes_get(gid, 'bitmapPresent'):
                        mv = eccodes.codes_get(gid, 'missingValue')
                        v[v == mv] = np.nan
                    a = v.reshape(nj, ni)
                    if not jpos:
                        a = a[::-1]
                    lev = None
                    try:
                        if eccodes.codes_get(gid, 'typeOfLevel') == 'isobaricInhPa':
                            lev = int(eccodes.codes_get(gid, 'level'))
                    except Exception:
                        pass
                    try:
                        sn = eccodes.codes_get(gid, 'shortName')
                    except Exception:
                        sn = '?'
                    lon0 = ((lo1 + 180) % 360) - 180
                    out.append(dict(param=sn, level=lev, grid=dict(lat0=min(la1, la2), lon0=lon0, dlat=dla, dlon=dlo, ny=nj, nx=ni), a=a))
                finally:
                    eccodes.codes_release(gid)
    return out


def indici(g, box, passo=1):
    """Righe e colonne della griglia g dentro la zona box (si ferma ai bordi del modello)."""
    i0 = max(0, math.ceil((box['s'] - g['lat0']) / g['dlat'] - 1e-6))
    i1 = min(g['ny'] - 1, math.floor((box['n'] - g['lat0']) / g['dlat'] + 1e-6))
    w = (box['w'] - g['lon0']) % 360
    e = (box['e'] - g['lon0']) % 360
    j0 = math.ceil(w / g['dlon'] - 1e-6)
    j1 = math.floor(e / g['dlon'] + 1e-6)
    j1 = min(j1, g['nx'] - 1)
    if i1 < i0 or j1 < j0:
        return None
    rows = np.arange(i0, i1 + 1, passo)
    cols = np.arange(j0, j1 + 1, passo)
    return dict(rows=rows, cols=cols, lat0=g['lat0'] + i0 * g['dlat'], lon0=((g['lon0'] + j0 * g['dlon'] + 180) % 360) - 180,
                dlat=g['dlat'] * passo, dlon=g['dlon'] * passo, ny=len(rows), nx=len(cols))


def taglia(campo, ix):
    return campo['a'][np.ix_(ix['rows'], ix['cols'])]


# ---------- grandezze derivate ----------
def ur_da_rugiada(t, td):  # °C -> %
    a, b = 17.625, 243.04
    return np.clip(100 * np.exp(a * td / (b + td) - a * t / (b + t)), 0, 100)


def vento(u, v):  # m/s -> km/h, gradi da cui viene
    return np.hypot(u, v) * 3.6, (np.degrees(np.arctan2(-u, -v)) + 360) % 360


def codice_ecmwf(tcc, prh, sfh, cape, ptype):
    """Codice tempo WMO per ECMWF (che non lo fornisce): dalla pioggia oraria media, la neve, il CAPE e le nuvole."""
    ww = np.where(tcc < 20, 0, np.where(tcc < 50, 1, np.where(tcc < 80, 2, 3))).astype(np.float32)
    neve = (ptype >= 5) & (ptype <= 8) | ((sfh > 0) & (sfh >= 0.5 * prh))
    ww = np.where((prh >= 0.1) & neve, np.where(prh < 1, 71, np.where(prh < 3, 73, 75)), ww)
    ww = np.where((prh >= 0.1) & ~neve, np.where(prh < 2.5, 61, np.where(prh < 7.6, 63, 65)), ww)
    ww = np.where((prh >= 1) & (cape >= 800), 95, ww)
    return np.where(np.isnan(tcc), np.nan, ww)


# ---------- DWD ----------
def url_dwd(dom, var, lev, run, h, nuovo=True):
    if nuovo:
        lv = 'lvt1/100/lv1/%d/' % (lev * 100) if lev else ''
        return 'https://opendata.dwd.de/weather/nwp/v1/m/%s/p/%s/%sr/%s/s/PT%03dH00M.grib2' % (dom, var.upper(), lv, run.strftime('%Y-%m-%dT%H:%M'), h)
    reg = 'germany' if dom == 'icon-d2' else 'europe'
    d = run.strftime('%Y%m%d%H')
    nome = var.lower() if dom == 'icon-d2' else var.upper()
    if lev:
        f = '%s_%s_regular-lat-lon_pressure-level_%s_%03d_%d_%s.grib2.bz2' % (dom, reg, d, h, lev, nome)
    else:
        f = '%s_%s_regular-lat-lon_single-level_%s_%03d_%s%s.grib2.bz2' % (dom, reg, d, h, '2d_' if dom == 'icon-d2' else '', nome)
    return 'https://opendata.dwd.de/weather/nwp/%s/grib/%02d/%s/%s' % (dom, run.hour, var.lower(), f)


def prendi_dwd_file(dom, var, lev, run, h):
    for nuovo in (True, False):
        b = scarica(url_dwd(dom, var, lev, run, h, nuovo))
        if b:
            c = leggi_grib(b)
            if c:
                return c[0]
    return None


def corsa_dwd(nome, m, ora):
    """Ultima corsa completa: guarda l'ultimo passo delle nuvole basse."""
    t = ora - dt.timedelta(hours=m['ritardo'])
    t = t.replace(minute=0, second=0, microsecond=0, hour=t.hour - t.hour % m['ogni'])
    for k in range(4):
        run = t - dt.timedelta(hours=k * m['ogni'])
        h = m['ore'][-1]
        if esiste(url_dwd(m['dom'], 'CLCL', None, run, h, True)) or esiste(url_dwd(m['dom'], 'CLCL', None, run, h, False)):
            return run
    return None


def lavora_dwd(nome, m, run):
    ore = m['ore']; nt = len(ore)
    lista = [(DWD_SL[k], None) for k in DWD_SL] + list(DWD_PL)
    if nome != 'icon_d2':
        lista = [x for x in lista if x[0] != 'LPI']
    R = {}
    def uno(job):
        var, lev, i, h = job
        if var == 'VMAX_10M' and h == 0:
            return job, None
        return job, prendi_dwd_file(m['dom'], var, lev, run, h)
    jobs = [(v, l, i, h) for (v, l) in lista for i, h in enumerate(ore)]
    ixp = ixs = None
    mancanti = 0
    with cf.ThreadPoolExecutor(12) as ex:
        for (var, lev, i, h), c in ex.map(uno, jobs):
            if c is None:
                if not (var == 'VMAX_10M' and h == 0):
                    mancanti += 1
                continue
            if ixp is None:
                ixp = indici(c['grid'], PUNTI); ixs = indici(c['grid'], STRADA, m['passo_strada'])
            key = (var, lev)
            if key not in R:
                R[key] = dict(p=np.full((nt, ixp['ny'], ixp['nx']), np.nan, np.float32),
                              s=np.full((nt, ixs['ny'], ixs['nx']), np.nan, np.float32) if var in ('CLCL', 'CLCM', 'CLCH') else None)
            R[key]['p'][i] = taglia(c, ixp)
            if R[key]['s'] is not None:
                R[key]['s'][i] = taglia(c, ixs)
    tot = len(jobs) - len(ore) * 0
    log(nome, run.isoformat(), 'file mancanti:', mancanti, 'su', len(jobs))
    if ixp is None or mancanti > 0.05 * len(jobs):
        raise RuntimeError('%s: troppi file mancanti (%d)' % (nome, mancanti))
    g = lambda v, l=None: R.get((v, l), {}).get('p')
    nan = np.full((nt, ixp['ny'], ixp['nx']), np.nan, np.float32)
    def oraria(acc):  # da accumulata dall'inizio a quantità nel passo
        if acc is None:
            return nan.copy()
        d = np.diff(acc, axis=0, prepend=acc[:1])
        d[0] = 0
        return np.clip(d, 0, None)
    pr = oraria(g('TOT_PREC'))
    sn = oraria(None if g('SNOW_GSP') is None else g('SNOW_GSP') + (g('SNOW_CON') if g('SNOW_CON') is not None else 0))
    u, v = g('U_10M'), g('V_10M')
    ws, wd = vento(u, v) if u is not None else (nan, nan)
    u7, v7 = g('U', 700), g('V', 700)
    ws7, wd7 = vento(u7, v7) if u7 is not None else (nan, nan)
    k = lambda x: (x - 273.15) if x is not None else nan
    P = {
        'cloud_cover': g('CLCT'), 'cloud_cover_low': g('CLCL'), 'cloud_cover_mid': g('CLCM'), 'cloud_cover_high': g('CLCH'),
        'relative_humidity_850hPa': g('RELHUM', 850), 'relative_humidity_700hPa': g('RELHUM', 700), 'relative_humidity_500hPa': g('RELHUM', 500),
        'precipitation': pr, 'snowfall': sn * 0.7, 'weather_code': g('WW'),
        'temperature_2m': k(g('T_2M')), 'dew_point_2m': k(g('TD_2M')), 'relative_humidity_2m': g('RELHUM_2M'),
        'wind_speed_10m': ws, 'wind_direction_10m': wd, 'wind_gusts_10m': g('VMAX_10M') * 3.6 if g('VMAX_10M') is not None else nan,
        'temperature_850hPa': k(g('T', 850)), 'wind_speed_700hPa': ws7, 'wind_direction_700hPa': wd7,
        'cape': g('CAPE_ML'), 'lightning_potential': g('LPI'), 'freezing_level_height': g('HZEROCL'), 'snowfall_height': g('SNOWLMT'),
    }
    Sx = {'cloud_cover_low': R.get(('CLCL', None), {}).get('s'), 'cloud_cover_mid': R.get(('CLCM', None), {}).get('s'), 'cloud_cover_high': R.get(('CLCH', None), {}).get('s')}
    hs = prendi_dwd_file(m['dom'], 'HSURF', None, run, 0)
    quota = taglia(hs, ixp) if hs else None
    return P, Sx, ixp, ixs, quota


# ---------- ECMWF ----------
def url_ec(run, h, tipo):
    d = run.strftime('%Y%m%d'); hh = '%02d' % run.hour
    return 'https://data.ecmwf.int/forecasts/%s/%sz/ifs/0p1/oper/%s%s0000-%dh-oper-fc-%s.grib2' % (d, hh, d, hh, h, tipo)


def corsa_ec(m, ora):
    t = ora - dt.timedelta(hours=m['ritardo'])
    t = t.replace(minute=0, second=0, microsecond=0, hour=t.hour - t.hour % 12)
    for k in range(3):
        run = t - dt.timedelta(hours=12 * k)
        if esiste(url_ec(run, m['ore'][-1], 'sfc')[:-6] + '.index'):
            return run
    return None


def prendi_ec(run, h, tipo, voglio):
    url = url_ec(run, h, tipo)
    idx = scarica(url[:-6] + '.index')
    if not idx:
        return []
    out = []
    for riga in idx.decode().splitlines():
        try:
            e = json.loads(riga)
        except Exception:
            continue
        lev = int(e['levelist']) if e.get('levelist') else None
        if (e['param'], lev) in voglio or (e['param'] in voglio and lev is None):
            b = scarica(url, (e['_offset'], e['_offset'] + e['_length'] - 1))
            if b:
                for c in leggi_grib(b):
                    c['param'], c['level'] = e['param'], lev
                    out.append(c)
    return out


def lavora_ec(nome, m, run):
    ore = m['ore']; nt = len(ore)
    R = {}; ixp = ixs = None; mancanti = 0
    vs = set(EC_SFC); vp = set(EC_PL)
    def uno(job):
        i, h = job
        return i, h, prendi_ec(run, h, 'sfc', vs) + prendi_ec(run, h, 'pl', vp)
    with cf.ThreadPoolExecutor(8) as ex:
        for i, h, cs in ex.map(uno, list(enumerate(ore))):
            if not cs:
                mancanti += 1; continue
            for c in cs:
                if ixp is None:
                    ixp = indici(c['grid'], PUNTI); ixs = indici(c['grid'], STRADA, m['passo_strada'])
                key = (c['param'], c['level'])
                if key not in R:
                    R[key] = dict(p=np.full((nt, ixp['ny'], ixp['nx']), np.nan, np.float32),
                                  s=np.full((nt, ixs['ny'], ixs['nx']), np.nan, np.float32) if c['param'] in ('lcc', 'mcc', 'hcc') else None)
                R[key]['p'][i] = taglia(c, ixp)
                if R[key]['s'] is not None:
                    R[key]['s'][i] = taglia(c, ixs)
    log(nome, run.isoformat(), 'passi mancanti:', mancanti, 'su', nt)
    if ixp is None or mancanti > 2:
        raise RuntimeError('%s: troppi passi mancanti (%d)' % (nome, mancanti))
    nan = np.full((nt, ixp['ny'], ixp['nx']), np.nan, np.float32)
    g = lambda v, l=None: R.get((v, l), {}).get('p', nan)
    def passo(acc):
        d = np.diff(acc, axis=0, prepend=acc[:1]); d[0] = 0
        return np.clip(d, 0, None) * 1000  # m -> mm
    dh = np.diff(np.array(ore), prepend=ore[0]).astype(np.float32); dh[0] = 1
    pr = passo(g('tp')); sf = passo(g('sf'))
    t2, td = g('2t') - 273.15, g('2d') - 273.15
    ws, wd = vento(g('10u'), g('10v')); ws7, wd7 = vento(g('u', 700), g('v', 700))
    pct = lambda x: x * 100 if np.nanmax(x) <= 1.01 else x
    tcc = pct(g('tcc'))
    P = {
        'cloud_cover': tcc, 'cloud_cover_low': pct(g('lcc')), 'cloud_cover_mid': pct(g('mcc')), 'cloud_cover_high': pct(g('hcc')),
        'relative_humidity_850hPa': g('r', 850), 'relative_humidity_700hPa': g('r', 700), 'relative_humidity_500hPa': g('r', 500),
        'precipitation': pr, 'snowfall': sf * 0.7, 'weather_code': codice_ecmwf(tcc, pr / dh[:, None, None], sf / dh[:, None, None], g('mucape'), g('ptype')),
        'temperature_2m': t2, 'dew_point_2m': td, 'relative_humidity_2m': ur_da_rugiada(t2, td),
        'wind_speed_10m': ws, 'wind_direction_10m': wd, 'wind_gusts_10m': g('10fg') * 3.6,
        'temperature_850hPa': g('t', 850) - 273.15, 'wind_speed_700hPa': ws7, 'wind_direction_700hPa': wd7,
        'cape': g('mucape'), 'lightning_potential': nan, 'freezing_level_height': nan, 'snowfall_height': nan,
    }
    Sx = {k2: pct(R[(p, None)]['s']) if (p, None) in R else None for k2, p in (('cloud_cover_low', 'lcc'), ('cloud_cover_mid', 'mcc'), ('cloud_cover_high', 'hcc'))}
    return P, Sx, ixp, ixs, None


# ---------- scrittura ----------
def scrivi(dest, nome, run, ore, P, Sx, ixp, ixs, quota):
    tmp = dest + '.nuovo'
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    nt = len(ore); ny, nx = ixp['ny'], ixp['nx']
    # punti: [ny][nx][var][t] int16, così la serie di un punto è un pezzo unico (una sola richiesta)
    A = np.full((ny, nx, len(VARS), nt), MISS16, np.int16)
    presenti = []
    for k, (v, sc) in enumerate(VARS):
        x = P.get(v)
        if x is None or np.all(np.isnan(x)):
            continue
        presenti.append(v)
        q = np.round(np.moveaxis(x, 0, -1) * sc)
        q = np.where(np.isnan(q), MISS16, np.clip(q, -32767, 32767)).astype(np.int16)
        A[:, :, k, :] = q
    A.tofile(os.path.join(tmp, 'punti.bin'))
    B = np.full((ixs['ny'], ixs['nx'], 3, nt), MISS8, np.uint8)
    for k, v in enumerate(VSTRADA):
        x = Sx.get(v)
        if x is None:
            continue
        q = np.round(np.moveaxis(x, 0, -1))
        B[:, :, k, :] = np.where(np.isnan(q), MISS8, np.clip(q, 0, 100)).astype(np.uint8)
    B.tofile(os.path.join(tmp, 'strada.bin'))
    if quota is not None:
        np.where(np.isnan(quota), MISS16, np.round(quota)).astype(np.int16).tofile(os.path.join(tmp, 'quota.bin'))
    t0 = int(run.timestamp())
    meta = dict(modello=nome, corsa=t0, corsa_iso=run.isoformat(), aggiornato=int(time.time()), tempi=[t0 + 3600 * h for h in ore],
                punti=dict(lat0=round(ixp['lat0'], 6), lon0=round(ixp['lon0'], 6), dlat=ixp['dlat'], dlon=ixp['dlon'], ny=ny, nx=nx,
                           vars=[v for v, _ in VARS], scale=[sc for _, sc in VARS], presenti=presenti, tipo='int16', mancante=MISS16,
                           ordine='[lat][lon][var][tempo]', quota=quota is not None),
                strada=dict(lat0=round(ixs['lat0'], 6), lon0=round(ixs['lon0'], 6), dlat=ixs['dlat'], dlon=ixs['dlon'], ny=ixs['ny'], nx=ixs['nx'],
                            vars=VSTRADA, tipo='uint8', mancante=MISS8, ordine='[lat][lon][var][tempo]'),
                note=dict(precipitazione='mm nel passo (1 ora, o 3 ore dove i tempi sono a 3 ore)', neve='cm nel passo (acqua x 0,7)',
                          temperatura='alla quota del modello (vedi quota.bin)'),
                fonte='Deutscher Wetterdienst (CC BY 4.0)' if nome.startswith('icon') else 'ECMWF (CC BY 4.0)')
    json.dump(meta, open(os.path.join(tmp, 'meta.json'), 'w'), separators=(',', ':'))
    shutil.rmtree(dest, ignore_errors=True)
    os.replace(tmp, dest)
    log(nome, 'scritto:', ny, 'x', nx, 'punti,', nt, 'tempi; variabili presenti', len(presenti), 'di', len(VARS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='sito')
    ap.add_argument('--solo')
    ap.add_argument('--forza', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ora = dt.datetime.now(UTC)
    stato_f = os.path.join(a.out, 'stato.json')
    stato = json.load(open(stato_f)) if os.path.exists(stato_f) else {}
    errori = 0
    for nome, m in MODELLI.items():
        if a.solo and nome != a.solo:
            continue
        try:
            run = corsa_ec(m, ora) if m['fonte'] == 'ecmwf' else corsa_dwd(nome, m, ora)
            if run is None:
                log(nome, ': nessuna corsa completa trovata, resta la precedente'); continue
            if not a.forza and stato.get(nome, {}).get('corsa') == int(run.timestamp()) and os.path.exists(os.path.join(a.out, nome, 'meta.json')):
                log(nome, ': corsa', run.isoformat(), 'già pubblicata'); continue
            t = time.time()
            P, Sx, ixp, ixs, quota = (lavora_ec if m['fonte'] == 'ecmwf' else lavora_dwd)(nome, m, run)
            scrivi(os.path.join(a.out, nome), nome, run, m['ore'], P, Sx, ixp, ixs, quota)
            stato[nome] = dict(corsa=int(run.timestamp()), corsa_iso=run.isoformat(), fatto=int(time.time()), secondi=int(time.time() - t))
        except Exception as e:
            errori += 1
            log(nome, ': ERRORE, resta la corsa precedente:', repr(e))
    stato['ultimo_giro'] = int(time.time())
    stato['log'] = LOG[-60:]
    json.dump(stato, open(stato_f, 'w'), separators=(',', ':'), indent=0)
    if errori == len([n for n in MODELLI if not a.solo or n == a.solo]):
        sys.exit(1)


if __name__ == '__main__':
    main()
