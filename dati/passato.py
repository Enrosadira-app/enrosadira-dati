#!/usr/bin/env python3
"""Prova sul passato: quanto hanno sbagliato i modelli sulle Dolomiti dal 1° novembre a oggi.

Prende le previsioni vecchie che hanno ancora un archivio pubblico:
  - NOAA GFS 0,25° (dominio pubblico, archivio su AWS)
  - ECMWF IFS e AIFS (CC BY 4.0, copia pubblica dell'archivio "open data")
e le confronta con le misure vere:
  - stazioni della Provincia di Bolzano (Open Data, CC0)
  - stazioni di GeoSphere Austria (CC BY 4.0)

Poi prova il "modello Enrosadira": allena su novembre (pesi e correzione dell'errore fisso per stazione e ora)
e misura il risultato su dicembre, che il modello non ha visto. Così il numero è onesto.

Uso: python dati/passato.py --dal 2026-11-01 --al 2026-12-29 --out passato
"""
import argparse, concurrent.futures as cf, datetime as dt, gzip, json, math, os, sys, time, csv, io
import numpy as np, requests
sys.path.insert(0, os.path.dirname(__file__))
from prendi import leggi_grib, log, S

UTC = dt.timezone.utc
CORTINA = (46.5405, 12.1357)
RAGGIO = 90  # km da Cortina per le stazioni
LEAD = list(range(6, 49, 6))  # ore di anticipo usate (corsa delle 00 UTC)
VAR = ['t', 'v', 'r', 'p']  # temperatura °C, vento km/h, raffica km/h, pioggia 6 h mm
NOMEV = {'t': 'Temperatura (°C)', 'v': 'Vento medio (km/h)', 'r': 'Raffiche (km/h)', 'p': 'Pioggia/neve in 6 ore (mm)'}


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def get(url, rng=None, tent=4, js=False):
    for k in range(tent):
        try:
            h = {'Range': 'bytes=%d-%d' % rng} if rng else {}
            r = S.get(url, headers=h, timeout=120)
            if r.status_code in (403, 404):
                return None
            r.raise_for_status()
            return r.json() if js else r.content
        except Exception as e:
            if k == tent - 1:
                log('errore', url[:140], e)
                return None
            time.sleep(2 + 5 * k)


# ---------------- misure vere ----------------
def stazioni_bz(dal, al):
    B = 'https://geoservices.buergernetz.bz.it/services/meteo/v1/'
    g = get(B + 'stations?coord_sys=EPSG:4326', js=True)
    if not g:
        log('Bolzano: elenco stazioni non raggiungibile'); return {}
    st = {}
    for f in g.get('features', g) if isinstance(g, dict) else g:
        q = f.get('properties', f)
        try:
            la, lo, alt = float(q['LAT']), float(q['LONG']), float(q['ALT'])
        except Exception:
            continue
        if km(CORTINA, (la, lo)) <= RAGGIO:
            st['bz:' + q['SCODE']] = dict(n=q.get('NAME_I') or q.get('NAME_D') or q['SCODE'], la=la, lo=lo, alt=alt, cod=q['SCODE'], rete='bz')
    log('Bolzano: stazioni entro', RAGGIO, 'km:', len(st))
    pezzi = []
    d = dal
    while d <= al:
        e = min(al, d + dt.timedelta(days=14)); pezzi.append((d, e)); d = e + dt.timedelta(days=1)

    def tz(s):
        s = str(s)
        off = '+02:00' if s.endswith('CEST') else '+01:00' if s.endswith('CET') else '+00:00'
        s = s.replace('CEST', '').replace('CET', '')
        try:
            return dt.datetime.fromisoformat(s + off).timestamp()
        except Exception:
            return None

    def uno(job):
        k, sen, a, b = job
        u = B + 'timeseries?station_code=%s&sensor_code=%s&output_format=JSON&date_from=%s&date_to=%s' % (
            st[k]['cod'], requests.utils.quote(sen), a.strftime('%Y%m%d'), (b + dt.timedelta(days=1)).strftime('%Y%m%d'))
        j = get(u, js=True) or []
        out = []
        for x in j if isinstance(j, list) else []:
            t = tz(x.get('DATE'))
            try:
                v = float(x.get('VALUE'))
            except Exception:
                continue
            if t is not None and math.isfinite(v):
                out.append((t, v))
        return k, sen, out

    jobs = [(k, s, a, b) for k in st for s in ('LT', 'WG', 'WG.BOE', 'N') for a, b in pezzi]
    raw = {}
    with cf.ThreadPoolExecutor(6) as ex:
        for k, sen, out in ex.map(uno, jobs):
            raw.setdefault(k, {}).setdefault(sen, []).extend(out)
    for k in st:
        r = raw.get(k, {})
        # LT °C (10 min), WG m/s (media 10 min), WG.BOE m/s (raffica), N mm (10 min)
        st[k]['m'] = dict(t=r.get('LT', []), v=[(t, x * 3.6) for t, x in r.get('WG', []) if 0 <= x < 80],
                          r=[(t, x * 3.6) for t, x in r.get('WG.BOE', []) if 0 <= x < 100], p=[(t, x) for t, x in r.get('N', []) if 0 <= x < 60], passo=600)
    n = sum(1 for k in st if st[k]['m']['t'])
    log('Bolzano: stazioni con temperature:', n)
    return st


def stazioni_at(dal, al):
    B = 'https://dataset.api.hub.geosphere.at/v1/station/historical/'
    for ds in ('klima-v2-1h', 'klima-v1-1h'):
        meta = get(B + ds + '/metadata', js=True)
        if meta and meta.get('stations'):
            break
    else:
        log('GeoSphere: elenco stazioni non raggiungibile'); return {}
    st = {}
    for q in meta['stations']:
        try:
            la, lo, alt = float(q['lat']), float(q['lon']), float(q.get('altitude') or 'nan')
        except Exception:
            continue
        if km(CORTINA, (la, lo)) <= RAGGIO and math.isfinite(alt) and q.get('is_active', True):
            st['at:%s' % q['id']] = dict(n=q.get('name', str(q['id'])), la=la, lo=lo, alt=alt, cod=str(q['id']), rete='at')
    log('GeoSphere (%s): stazioni entro %d km: %d' % (ds, RAGGIO, len(st)))
    a, b = dal.strftime('%Y-%m-%dT00:00'), (al + dt.timedelta(days=3)).strftime('%Y-%m-%dT00:00')

    def uno(k):
        for par in ('tl,ff,ffx,rr', 'tl,ff,rr'):
            j = get(B + ds + '?parameters=%s&station_ids=%s&start=%s&end=%s&output_format=geojson' % (par, st[k]['cod'], a, b), js=True)
            if j and j.get('features'):
                ts = [dt.datetime.fromisoformat(x.replace('Z', '+00:00')).timestamp() for x in j['timestamps']]
                P = j['features'][0]['properties']['parameters']
                serie = lambda p, f=1: [(t, v * f) for t, v in zip(ts, (P.get(p) or {}).get('data') or []) if v is not None]
                # ff e ffx in m/s; il valore dell'ora è riferito alla fine dell'ora
                return k, dict(t=serie('tl'), v=serie('ff', 3.6), r=serie('ffx', 3.6), p=serie('rr'), passo=3600)
        return k, None

    with cf.ThreadPoolExecutor(4) as ex:
        for k, m in ex.map(uno, list(st)):
            if m:
                st[k]['m'] = m
    st = {k: v for k, v in st.items() if 'm' in v}
    log('GeoSphere: stazioni con dati:', len(st))
    return st


def misure_orarie(st):
    """Per ogni stazione e ora (epoca in ore): t, v istantanei all'ora; r max nelle 3 ore prima; p somma 6 ore prima."""
    out = {}
    for k, s in st.items():
        m = s['m']; passo = m['passo']; o = {}
        for var in VAR:
            serie = sorted(m.get(var) or [])
            if not serie:
                continue
            T = np.array([x[0] for x in serie]); V = np.array([x[1] for x in serie], float)
            ore = np.unique(np.floor(T / 3600).astype(int))
            for h in ore:
                t0 = h * 3600
                if var == 't':
                    sel = np.abs(T - t0) <= 600 if passo == 600 else (T == t0)
                    if sel.any(): o[(var, h)] = float(V[sel].mean())
                elif var == 'v':
                    sel = (T > t0 - 1800) & (T <= t0 + 1800) if passo == 600 else (T == t0)
                    if sel.any(): o[(var, h)] = float(V[sel].mean())
                elif var == 'r':
                    sel = (T > t0 - 3 * 3600) & (T <= t0)
                    if sel.sum() >= (15 if passo == 600 else 3): o[(var, h)] = float(V[sel].max())
                else:
                    sel = (T > t0 - 6 * 3600) & (T <= t0)
                    if sel.sum() >= (30 if passo == 600 else 5): o[(var, h)] = float(V[sel].sum())
        out[k] = o
    return out


# ---------------- previsioni vecchie ----------------
def bilin(c, la, lo):
    g, a = c['grid'], c['a']
    fi = (la - g['lat0']) / g['dlat']; fj = ((lo - g['lon0']) % 360) / g['dlon']
    i, j = int(math.floor(fi)), int(math.floor(fj)); di, dj = fi - i, fj - j
    if i < 0 or i + 1 >= g['ny']:
        return float('nan')
    j1 = (j + 1) % g['nx']
    v = (a[i, j] * (1 - di) * (1 - dj) + a[i + 1, j] * di * (1 - dj) + a[i, j1] * (1 - di) * dj + a[i + 1, j1] * di * dj)
    return float(v)


def punti(c, st):
    return {k: bilin(c, s['la'], s['lo']) for k, s in st.items()}


# --- GFS ---
GFS = 'https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.%s/00/atmos/gfs.t00z.pgrb2.0p25.f%03d'


def idx_gfs(txt):
    righe = [r.split(':') for r in txt.decode().splitlines() if r.strip()]
    out = []
    for i, r in enumerate(righe):
        fine = int(righe[i + 1][1]) - 1 if i + 1 < len(righe) else None
        out.append(dict(var=r[3], liv=r[4], fc=r[5], a=int(r[1]), b=fine))
    return out


def campi_gfs(d, L, voglio):
    u = GFS % (d.strftime('%Y%m%d'), L)
    ix = get(u + '.idx')
    if not ix:
        return {}
    res = {}
    for e in idx_gfs(ix):
        for nome, (var, liv, fc) in voglio.items():
            if e['var'] == var and e['liv'] == liv and (fc is None or e['fc'] == fc) and nome not in res:
                b = get(u, (e['a'], e['b']) if e['b'] else None) if e['b'] else None
                if b:
                    cs = leggi_grib(b)
                    if cs: res[nome] = cs[0]
    return res


# --- ECMWF (IFS e AIFS) ---
EC_BASI = ['https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com', 'https://storage.googleapis.com/ecmwf-open-data',
           'https://ai4edataeuwest.blob.core.windows.net/ecmwf']


def ec_url(base, model, d, L):
    D = d.strftime('%Y%m%d')
    if model == 'ifs':
        return ['%s/%s/00z/ifs/0p25/oper/%s000000-%dh-oper-fc.grib2' % (base, D, D, L),
                '%s/%s/00z/ifs/0p1/oper/%s000000-%dh-oper-fc-sfc.grib2' % (base, D, D, L)]
    return ['%s/%s/00z/aifs-single/0p25/oper/%s000000-%dh-oper-fc.grib2' % (base, D, D, L),
            '%s/%s/00z/aifs/0p25/oper/%s000000-%dh-oper-fc.grib2' % (base, D, D, L)]


SCELTA = {}


def campi_ec(model, d, L, voglio):
    cand = SCELTA.get(model)
    lista = [cand] if cand else [(b, i) for b in EC_BASI for i in range(2)]
    for b, i in lista:
        u = ec_url(b, model, d, L)[i]
        ix = get(u[:-6] + '.index', tent=2)
        if not ix:
            continue
        SCELTA[model] = (b, i)
        res = {}
        for r in ix.decode().splitlines():
            try:
                e = json.loads(r)
            except Exception:
                continue
            if e.get('param') in voglio and e.get('levtype', 'sfc') == 'sfc' and e['param'] not in res:
                g = get(u, (e['_offset'], e['_offset'] + e['_length'] - 1))
                if g:
                    cs = leggi_grib(g)
                    if cs: res[e['param']] = cs[0]
        return res
    return {}


def quota_da_pressione(sp, msl, t2k):
    """Quota del terreno del modello dalla pressione al suolo e al livello del mare (formula ipsometrica)."""
    z = 0.0
    for _ in range(3):
        tv = t2k + 0.0065 * z / 2
        z = 287.05 * tv / 9.80665 * math.log(msl / sp)
    return z


def prendi_modelli(st, giorni):
    """F[modello][(var, stazione, ora_valida, L)] = valore. Quote dei modelli per la correzione di temperatura."""
    F = {'gfs': {}, 'ecmwf_ifs': {}, 'ecmwf_aifs': {}}
    Q = {}

    def gfs(job):
        d, L = job
        vog = {'t': ('TMP', '2 m above ground', None), 'u': ('UGRD', '10 m above ground', None), 'w': ('VGRD', '10 m above ground', None),
               'r': ('GUST', 'surface', None), 'p': ('APCP', 'surface', '%d-%d hour acc fcst' % (L - 6, L))}
        if 'gfs' not in Q:
            vog['z'] = ('HGT', 'surface', None)
        return d, L, campi_gfs(d, L, vog)

    def ec(model):
        def f(job):
            d, L = job
            vog = {'2t', '10u', '10v', 'tp'} | ({'10fg'} if model == 'ifs' else set()) | (set() if 'ecmwf_' + model in Q else {'sp', 'msl'})
            return d, L, campi_ec(model, d, L, vog)
        return f

    jobs = [(d, L) for d in giorni for L in LEAD]
    for nome, fn in (('gfs', gfs), ('ecmwf_ifs', ec('ifs')), ('ecmwf_aifs', ec('aifs'))):
        t0 = time.time(); fatti = 0; tpprec = {}
        with cf.ThreadPoolExecutor(12) as ex:
            for d, L, cs in ex.map(fn, jobs):
                if not cs:
                    continue
                fatti += 1
                h = int((d.timestamp() + L * 3600) // 3600)
                if nome == 'gfs':
                    if 'z' in cs: Q['gfs'] = punti(cs['z'], st)
                    T = punti(cs['t'], st) if 't' in cs else {}
                    U = punti(cs['u'], st) if 'u' in cs else {}; W = punti(cs['w'], st) if 'w' in cs else {}
                    R = punti(cs['r'], st) if 'r' in cs else {}; P = punti(cs['p'], st) if 'p' in cs else {}
                    for k in st:
                        if k in T: F[nome][('t', k, h, L)] = T[k] - 273.15
                        if k in U and k in W: F[nome][('v', k, h, L)] = math.hypot(U[k], W[k]) * 3.6
                        if k in R: F[nome][('r', k, h, L)] = R[k] * 3.6
                        if k in P: F[nome][('p', k, h, L)] = max(0.0, P[k])
                else:
                    T = punti(cs['2t'], st) if '2t' in cs else {}
                    if nome not in Q and 'sp' in cs and 'msl' in cs and T:
                        SP, MS = punti(cs['sp'], st), punti(cs['msl'], st)
                        Q[nome] = {k: quota_da_pressione(SP[k], MS[k], T[k]) for k in st}
                    U = punti(cs['10u'], st) if '10u' in cs else {}; W = punti(cs['10v'], st) if '10v' in cs else {}
                    R = punti(cs['10fg'], st) if '10fg' in cs else {}
                    TP = punti(cs['tp'], st) if 'tp' in cs else {}
                    tpprec[(d, L)] = TP
                    for k in st:
                        if k in T: F[nome][('t', k, h, L)] = T[k] - 273.15
                        if k in U and k in W: F[nome][('v', k, h, L)] = math.hypot(U[k], W[k]) * 3.6
                        if k in R: F[nome][('r', k, h, L)] = R[k] * 3.6
        if tpprec:  # pioggia ECMWF: differenza fra due passi (accumulata dall'inizio, in metri)
            for (d, L), TP in tpprec.items():
                prima = {k: 0.0 for k in st} if L == 6 else tpprec.get((d, L - 6))
                if not prima: continue
                h = int((d.timestamp() + L * 3600) // 3600)
                for k in st:
                    if k in TP and k in prima:
                        F[nome][('p', k, h, L)] = max(0.0, (TP[k] - prima[k]) * 1000)
        log('%s: %d passi su %d in %.0f s (fonte %s)' % (nome, fatti, len(jobs), time.time() - t0, SCELTA.get(nome.split('_')[-1], '-')))
    return F, Q


# ---------------- confronto e modello Enrosadira ----------------
def banda(L):
    return 'oggi-domani (6-24 h)' if L <= 24 else 'dopodomani (30-48 h)'


def corretto(F, Q, st):
    """Temperatura portata alla quota vera della stazione (0,65 °C ogni 100 m), come fa l'app."""
    for m in F:
        if m not in Q:
            continue
        for key in list(F[m]):
            if key[0] == 't':
                k = key[1]; zq = Q[m].get(k)
                if zq is not None and math.isfinite(zq):
                    F[m][key] += 0.0065 * (zq - st[k]['alt'])


def misura(errori):
    e = np.array(errori, float)
    if not len(e):
        return None
    return dict(mae=round(float(np.mean(np.abs(e))), 2), bias=round(float(np.mean(e)), 2), n=int(len(e)))


def analizza(F, O, st, taglio):
    modelli = [m for m in F if F[m]]
    righe = []  # (var, stazione, h, L, oss, {modello: valore})
    chiavi = set()
    for m in modelli:
        chiavi |= set(F[m])
    for (v, k, h, L) in sorted(chiavi):
        o = O.get(k, {}).get((v, h))
        if o is None:
            continue
        f = {m: F[m][(v, k, h, L)] for m in modelli if (v, k, h, L) in F[m]}
        if len(f) == len(modelli):  # stesso campione per tutti: confronto giusto
            righe.append((v, k, h, L, o, f))
    log('coppie previsione-misura con tutti i modelli:', len(righe))
    train = [r for r in righe if r[2] * 3600 < taglio]
    test = [r for r in righe if r[2] * 3600 >= taglio]

    # pesi e correzione: per variabile, stazione, ora UTC e banda; se pochi dati, per variabile e stazione
    def chiave(r, fine=True):
        return (r[0], r[1], (r[2] % 24), banda(r[3])) if fine else (r[0], r[1])
    A = {}
    for r in train:
        for fine in (True, False):
            for m, x in r[5].items():
                A.setdefault((chiave(r, fine), m), []).append(x - r[4])

    def stima(r):
        if r[0] == 'p':  # pioggia: niente errore fisso, solo media pesata (la pioggia non si corregge così)
            fs = list(r[5].values()); return max(0.0, float(np.mean(fs)))
        num = den = 0.0
        for m, x in r[5].items():
            e = A.get((chiave(r, True), m))
            if not e or len(e) < 8:
                e = A.get((chiave(r, False), m))
            if not e or len(e) < 8:
                num += x; den += 1; continue
            b = float(np.mean(e)); s2 = float(np.var(e)) + 0.25
            w = 1 / s2; num += w * (x - b); den += w
        y = num / den
        return max(0.0, y) if r[0] in ('v', 'r') else y

    res = {'tutto': {}, 'prova_dicembre': {}, 'stazioni': {}}
    for nome, insieme in (('tutto', righe), ('prova_dicembre', test)):
        for v in VAR:
            for b in ('oggi-domani (6-24 h)', 'dopodomani (30-48 h)'):
                sel = [r for r in insieme if r[0] == v and banda(r[3]) == b]
                if not sel: continue
                d = {m: misura([r[5][m] - r[4] for r in sel]) for m in modelli}
                d['media dei modelli'] = misura([np.mean(list(r[5].values())) - r[4] for r in sel])
                if nome == 'prova_dicembre':
                    d['Enrosadira (allenato su novembre)'] = misura([stima(r) - r[4] for r in sel])
                res[nome].setdefault(v, {})[b] = d
    for k in st:
        for v in ('t', 'v'):
            sel = [r for r in righe if r[1] == k and r[0] == v]
            if len(sel) < 20: continue
            res['stazioni'].setdefault(k, dict(n=st[k]['n'], alt=round(st[k]['alt']), km=round(km(CORTINA, (st[k]['la'], st[k]['lo'])))))[v] = \
                {m: misura([r[5][m] - r[4] for r in sel]) for m in modelli}
    return res, righe


def scrivi_riassunto(res, dest, info):
    L = ['# Prova sul passato', '', 'Periodo: %s. Stazioni entro %d km da Cortina: %d (Bolzano %d, Austria %d).' % (
        info['periodo'], RAGGIO, info['n_st'], info['n_bz'], info['n_at']),
        'Errore medio (MAE): quanto sbaglia in media. Bias: + vuol dire che prevede troppo, - troppo poco.', '',
        'Temperatura già portata alla quota vera della stazione (0,65 °C ogni 100 m), come nell\'app.', '']
    for nome, tit in (('tutto', 'Tutto il periodo'), ('prova_dicembre', 'Prova onesta: dicembre (il modello Enrosadira ha imparato solo da novembre)')):
        L += ['## ' + tit, '']
        for v, bande in res[nome].items():
            for b, d in bande.items():
                L.append('**%s, %s**' % (NOMEV[v], b)); L.append('')
                L.append('| modello | MAE | bias | campioni |'); L.append('|---|---|---|---|')
                for m, x in sorted(d.items(), key=lambda kv: kv[1]['mae'] if kv[1] else 99):
                    if x: L.append('| %s | %.2f | %+.2f | %d |' % (m, x['mae'], x['bias'], x['n']))
                L.append('')
    L += ['## Stazioni (temperatura, errore medio)', '']
    for k, s in sorted(res['stazioni'].items(), key=lambda kv: kv[1]['km']):
        if 't' in s:
            L.append('- %s (%d m, %d km): ' % (s['n'], s['alt'], s['km']) + ', '.join('%s %.1f° (bias %+.1f)' % (m, x['mae'], x['bias']) for m, x in s['t'].items() if x))
    open(os.path.join(dest, 'riassunto.md'), 'w').write('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dal', default='2026-11-01'); ap.add_argument('--al', default=None)
    ap.add_argument('--out', default='passato')
    a = ap.parse_args()
    dal = dt.datetime.fromisoformat(a.dal).replace(tzinfo=UTC)
    al = dt.datetime.fromisoformat(a.al).replace(tzinfo=UTC) if a.al else dt.datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0) - dt.timedelta(days=2)
    os.makedirs(a.out, exist_ok=True)
    giorni = []
    d = dal
    while d <= al:
        giorni.append(d); d += dt.timedelta(days=1)
    log('giorni:', len(giorni), dal.date(), '->', al.date())
    st = {}
    st.update(stazioni_bz(dal, al + dt.timedelta(days=2)))
    st.update(stazioni_at(dal, al))
    st = {k: s for k, s in st.items() if 'm' in s}
    O = misure_orarie(st)
    log('misure orarie pronte')
    F, Q = prendi_modelli(st, giorni)
    corretto(F, Q, st)
    taglio = dt.datetime(2026, 12, 1, tzinfo=UTC).timestamp()
    if dal.timestamp() >= taglio or al.timestamp() < taglio:
        taglio = (dal.timestamp() + al.timestamp()) / 2
    res, righe = analizza(F, O, st, taglio)
    info = dict(periodo='%s - %s' % (dal.date(), al.date()), n_st=len(st), n_bz=sum(1 for k in st if k.startswith('bz:')),
                n_at=sum(1 for k in st if k.startswith('at:')), fonti_ecmwf={k: v[0] for k, v in SCELTA.items()},
                quote_modelli={m: {k: round(z) for k, z in q.items() if math.isfinite(z)} for m, q in Q.items()},
                passi={m: len({(k[2], k[3]) for k in F[m]}) for m in F}, registro=__import__('prendi').LOG[-80:])
    json.dump(dict(info=info, risultati=res), open(os.path.join(a.out, 'risultati.json'), 'w'), ensure_ascii=False, indent=1)
    scrivi_riassunto(res, a.out, info)
    # tutte le coppie, per imparare i pesi anche dopo
    buf = io.StringIO(); w = csv.writer(buf)
    mods = sorted(F)
    w.writerow(['var', 'stazione', 'ora_utc', 'anticipo_h', 'misura'] + mods)
    for v, k, h, L, o, f in righe:
        w.writerow([v, k, dt.datetime.fromtimestamp(h * 3600, UTC).strftime('%Y-%m-%dT%H'), L, round(o, 2)] + [round(f[m], 2) if m in f else '' for m in mods])
    with gzip.open(os.path.join(a.out, 'coppie.csv.gz'), 'wt') as g:
        g.write(buf.getvalue())
    json.dump({k: dict(n=s['n'], la=s['la'], lo=s['lo'], alt=s['alt']) for k, s in st.items()}, open(os.path.join(a.out, 'stazioni.json'), 'w'), ensure_ascii=False)
    log('fatto')


if __name__ == '__main__':
    main()
