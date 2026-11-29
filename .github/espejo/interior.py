# Lee el escrutinio provisional del Ministerio del Interior y lo deja en n.json con el formato de urna29.com:
# {escrutado, participacion, avances:[{h,p}], partidos:[{id,n,esc,pct,votos}], provincias:[{ab,escrutado,pct,esc}], sondeos?}
import json, os, sys, urllib.request

ORIGEN = 'https://resultados.29neleccionesgenerales.es'
FUENTE = ORIGEN + '/backend-difu/scope/data/getScopeData/00000000000000000000000b/1/2/0/1/30'
AGR = {'1': 'psoe', '7': 'pp', '6': 'vox', '13': 'fa', '12': 'podemos', '3': 'salf', '47': 'd21', '42': 'junts',
       '43': 'erc', '70': 'pnv', '133': 'bildu', '109': 'bng', '28': 'cc', '67': 'upn'}
NOMBRE = {'psoe': 'PSOE', 'pp': 'PP', 'vox': 'Vox', 'fa': 'Frente Amplio', 'podemos': 'Podemos', 'salf': 'SALF',
          'd21': 'D21', 'junts': 'Junts', 'erc': 'ERC', 'pnv': 'PNV', 'bildu': 'EH Bildu', 'bng': 'BNG', 'cc': 'CC', 'upn': 'UPN'}
PROV = dict(zip(['%02d' % i for i in range(1, 53)], 'ALA ALB ALI ALM AVI BAD BAL BCN BUR CAC CAD CAS CRE COD COR CUE GIR GRA GUA GIP HUL HUE JAE LEO LLE RIO LUG MAD MAL MUR NAV OUR AST PAL LPA PON SAL TFE CAN SEG SEV SOR TAR TER TOL VLC VAL BIZ ZAM ZAR CEU MEL'.split()))

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (urna29.com)', 'Accept': 'application/json', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)

def v(x):
    if isinstance(x, dict) and ('pro' in x or 'def' in x):
        x = x.get('pro', x.get('def'))
    try:
        return float(x) if x is not None else None
    except (TypeError, ValueError):
        return None

def escr(e):
    for k in ('porcCensoNocheEscrutado', 'porcMesasEscrutadas'):
        n = v(e.get(k))
        if n is not None:
            return n
    return 0.0

if os.path.exists('cat.json'):
    cat = json.load(open('cat.json'))
else:
    p = next(e for e in get(ORIGEN + '/backend-difu/nomenclator/getPartidosColorAgrup')['elecciones'] if e['eleccion'] == 2)['convocatoria']['11-26']['partidos']
    cat = {k: [str(x['agrupacion']), x['siglas']] for k, x in p.items()}
    json.dump(cat, open('cat.json', 'w'))

def partido(cod):
    cod = str(cod)
    e = cat.get(cod)
    agr = e[0] if e else cod
    i = AGR.get(agr)
    n = NOMBRE[i] if i else (e[1] if e else (cat[agr][1] if agr in cat else 'Otros'))
    return i, n

j = get(FUENTE)
s = j.get('scope') or j
av = [{'h': a['hora'], 'p': v(a.get('participacion'))} for a in ((s.get('avances') or {}).get('avances') or []) if v(a.get('participacion')) is not None]
d = {'escrutado': 0, 'participacion': None, 'avances': av, 'partidos': [], 'provincias': []}
e = s.get('escrutinio')
if e and escr(e) > 0:
    d['escrutado'] = escr(e)
    d['participacion'] = v(e.get('participacion'))
    for p in e.get('partidos') or []:
        if not p.get('codigo') or p['codigo'] == '00':
            continue
        i, n = partido(p['codigo'])
        d['partidos'].append({'id': i, 'n': n, 'esc': int(v(p.get('cargos')) or 0), 'pct': v(p.get('porcentaje')), 'votos': v(p.get('votos'))})
for m in j.get('mapa') or []:
    ab = PROV.get(str(m.get('codigo')).zfill(2))
    pe = m.get('escrutinio')
    if not ab or not pe or not escr(pe) > 0:
        continue
    pct, esc = {}, {}
    for p in pe.get('partidos') or []:
        if not p.get('codigo') or p['codigo'] == '00':
            continue
        i, _ = partido(p['codigo'])
        if not i:
            continue
        if v(p.get('porcentaje')) is not None:
            pct[i] = round(pct.get(i, 0) + v(p.get('porcentaje')), 2)
        if v(p.get('cargos')):
            esc[i] = esc.get(i, 0) + int(v(p.get('cargos')))
    d['provincias'].append({'ab': ab, 'escrutado': escr(pe), 'pct': pct, 'esc': esc})
if os.path.exists('sondeos.json'):
    d['sondeos'] = json.load(open('sondeos.json'))
json.dump(d, open('n.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('escrutado', d['escrutado'], 'partidos', len(d['partidos']), 'provincias', len(d['provincias']), 'avances', av)
