#!/usr/bin/env python3
"""SmartMed 2 — Python 3.10+, local web application, no external packages. Run: python SmartMed.py [--port 8000] [--data additional.csv] All search, grouping, comparison and rendering logic is Python. """
import argparse
import csv
from dataclasses import dataclass, asdict
from decimal import Decimal, InvalidOperation
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
import re
import unicodedata
from urllib.parse import parse_qs, urlencode, urlparse
import webbrowser

MMA = 'https://medicament.ma/medicament/'
PARA = 'https://generique.medicament.ma/medicament/1196-doliprane-500-mg-comprim-scable'
D_LIST = 'https://medicament.ma/listing-des-medicaments/page/11/?lettre=D'
O_LIST = 'https://medicament.ma/listing-des-medicaments/page/4/?lettre=O'
AMOX1 = 'https://generique.medicament.ma/medicament/1463-neomox-1-g-comprim-dispersible'
AMOX5 = 'https://generique.medicament.ma/medicament/5714-streptocid-500-mg-comprim-dispersible'

@dataclass(frozen=True)
class Medicine:
    nom: str
    molecule: str
    dosage: str
    forme: str
    conditionnement: str
    unites: int | None
    prix: Decimal
    source: str


def norm(s):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', s.casefold())
                            if not unicodedata.combining(c)).split())


def strength(s):
    s = norm(s)
    # Only normalize simple mass strengths; never convert concentrations or combinations.
    m = re.fullmatch(r'(\d+(?:[.,]\d+)?)\s*(g|mg|µg|μg|mcg)', s)
    if m:
        amount = Decimal(m[1].replace(',', '.'))
        factor = {'g': Decimal(1000), 'mg': Decimal(1), 'μg': Decimal('.001'), 'µg': Decimal('.001'), 'mcg': Decimal('.001')}[m[2]]
        return f'{amount * factor:f}'.rstrip('0').rstrip('.') if (amount * factor) % 1 else str(int(amount * factor))
    return s


def ingredients(s):
    return tuple(sorted(norm(i) for i in s.split('|')))


def key(m):
    return norm(m.nom), ingredients(m.molecule), strength(m.dosage), norm(m.forme), norm(m.conditionnement)


def build_catalog():
    items = []
    def add(n, dci, d, f, pack, p, url):
        units = pack if isinstance(pack, int) else None
        packaging = f'Boîte de {pack}' if units else pack
        items.append(Medicine(n, dci, d, f, packaging, units, Decimal(str(p)), url))
    def rows(dci, data, url):
        for n,d,f,b,p in data: add(n,dci,d,f,b,p,url)
    c='Comprimé'; sc='Comprimé sécable'; eff='Comprimé effervescent'; ec='Comprimé effervescent sécable'; pel='Comprimé pelliculé'; en='Comprimé enrobé'; oro='Comprimé orodispersible'; gel='Gélule'; sac='Sachet'; sup='Suppositoire'; sol='Solution buvable'; disp='Comprimé dispersible'
    rows('Paracétamol',[
        ('Doliprane','1000 mg',ec,8,13.70),('Doliprane','1000 mg',sc,10,13.10),('Doliprane','1000 mg',sup,10,13.40),
        ('Doliprane','100 mg',sac,12,8.10),('Doliprane','100 mg',sup,10,8.10),('Doliprane','150 mg',sac,12,9.10),('Doliprane','150 mg',sup,10,9.10),
        ('Doliprane','200 mg',sac,12,10.50),('Doliprane','200 mg',sup,10,11),('Doliprane','300 mg',sac,12,12),('Doliprane','300 mg',sup,10,12),
        ('Doliprane','500 mg',eff,16,14.80),('Doliprane','500 mg',sc,20,9.60),('Doliprane','500 mg',gel,16,14.30),('Doliprane','500 mg',sac,12,13.40),
    ],D_LIST)
    rows('Paracétamol',[
        ('Andol','1000 mg',eff,8,14.50),('Andol','1000 mg',sc,8,9.90),('Andol','500 mg',eff,16,14),('Andol','3 %',sol,'Flacon de 90 ml',16.40),
        ('Cetamyl','1000 mg',sc,10,12.30),('Cetamyl','1000 mg',eff,8,13.50),('Cetamyl','3 %',sol,'Flacon de 90 ml',16),('Cetamyl','500 mg',eff,20,14.30),('Cetamyl','500 mg',sac,12,13.40),
        ('Claradol','500 mg',eff,16,16),('Doli Pediatrique','3 %',sol,'Flacon de 90 ml',16.40),
    ],PARA)
    add('Dolostop','Paracétamol','100 mg',sac,24,13.20,MMA+'dolostop-100mg-sachet/')
    add('Dolostop','Paracétamol','100 mg',sac,12,7.50,MMA+'dolostop-100mg-sachet-2/')
    add('Efferalgan','Paracétamol','500 mg',eff,16,14.90,MMA+'efferalgan-500-mg-comprime-effervescent/')
    for n,f,p,slug in [('Brufen',en,33,'brufen-400-mg-comprime-enrobe'),('Dolifen',pel,27.10,'dolifen-400-mg-comprime-pellicule'),('No-Dol Fen',pel,28,'no-dol-fen-400-mg-comprime-pellicule'),('Nurodol',en,28,'nuradol-400-mg-comprimes-enrobes')]:
        add(n,'Ibuprofène','400 mg',f,30,p,MMA+slug+'/')
    rows('Ibuprofène', [('Intralgis','200 mg',pel,20,21.20),('Intralgis','100 mg / 5 ml','Suspension buvable','Flacon de 150 ml',20.60),('No-Dol Fen','20 mg / ml','Suspension orale','Flacon de 150 ml',21),('Ibuphil','5 %','Gel','Tube de 50 g',34.60)], 'https://medicament.ma/?choice=generique&s=4203')
    for n,f,b,p,slug in [('Cetiral',pel,15,42.80,'cetiral-10-mg-comprime-pellicule'),('Cezin',c,7,10.30,'cezin-10-mg-comprime-5'),('Aler-Z',pel,7,21.50,'aler-z-10mg-comprime-pellicule')]:
        add(n,'Cétirizine','10 mg',f,b,p,MMA+slug+'/')
    rows('Oméprazole', [('Omegen','10 mg',gel,28,47.80),('Omegen','10 mg',gel,14,24.70),('Omegen','10 mg',gel,7,14.10),('Omegen','20 mg',gel,28,66.30),('Omegen','20 mg',gel,14,35.50),('Omegen','20 mg',gel,7,24.30)],O_LIST)
    add('Omepral','Oméprazole','20 mg',gel,14,49.30,MMA+'omepral-20-mg-gelule/')
    add('Prazol','Oméprazole','20 mg',gel,28,89.70,MMA+'prazol-20-mg-gelule-3/')
    add('Spasfon','Phloroglucinol | Triméthylphloroglucinol','80 mg (dosage affiché)',en,30,21.10,MMA+'spasfon-80-mg-comprime-enrobe/')
    add('Megasfon','Phloroglucinol','80 mg',oro,10,18.30,MMA+'megasfon-80-mg-80-mg-comprime-pellicule/')
    add('Megasfon','Phloroglucinol','80 mg',oro,20,32.10,MMA+'megasfon-80-mg80-mg-comprime-pellicule/')
    # Antibiotic entries are catalog information only, not treatment recommendations.
    for n,b,p in [('Amoxicilline SP',12,51.40),('Amoxil',12,51.40),('Biomox',12,51.40),('Clamoxyl',12,51.40),('Starmox',12,51.40),('Aximycine',14,59.90),('Dispamox',14,59.90),('Neomox',14,59.90),('Starmox',16,68.20),('Aximycine',24,90.40),('Biomox',24,90.40),('Dispamox',24,90.40),('Neomox',24,90.40),('Amoxil',24,96.90)]:
        add(n,'Amoxicilline','1000 mg',disp,b,p,AMOX1)
    for n,b,p in [('Amoxicilline SP',12,32.30),('Amoxil',12,32.30),('Clamoxyl',12,32.30),('Dispamox',12,32.30),('Neomox',12,32.30),('Starmox',12,32.30),('Aximycine',16,43.10),('Starmox',16,43.10),('Amoxicilline SP',24,56.90),('Aximycine',24,56.90),('Neomox',24,56.90),('Amoxil',24,61.20)]:
        add(n,'Amoxicilline','500 mg',disp,b,p,AMOX5)
    return items


MEDS = build_catalog()


def load_csv(path):
    """Merge additional or updated rows; source is required for each row."""
    result = {}
    with open(path, encoding='utf-8-sig', newline='') as f:
        for i,r in enumerate(csv.DictReader(f), 2):
            try:
                p=Decimal(r['prix'].replace(',','.'))
                u=int(r['unites']) if r['unites'].strip() else None
                url=r['source'].strip()
                fields=[r[k].strip() for k in ('nom','molecule','dosage','forme','conditionnement')]
                if not all(fields) or not p.is_finite() or p<=0 or (u is not None and u<=0) or urlparse(url).scheme not in ('http','https') or not urlparse(url).netloc:
                    raise ValueError('champs invalides')
                m=Medicine(*fields,u,p,url)
                result[key(m)]=m
            except (KeyError, AttributeError, ValueError, InvalidOperation) as e:
                raise ValueError(f'CSV, ligne {i}: {e}') from e
    merged={key(m):m for m in MEDS}; merged.update(result)
    return list(merged.values())


def search_meds(query, molecule='', forme=''):
    terms=norm(query).split()
    return [m for m in MEDS if all(t in norm(' '.join((m.nom,m.molecule,m.dosage,m.forme,m.conditionnement))) for t in terms)
            and (not molecule or m.molecule==molecule) and (not forme or m.forme==forme)]


def alternatives(m):
    same=[]; other=[]
    for a in MEDS:
        if key(a)==key(m) or ingredients(a.molecule)!=ingredients(m.molecule): continue
        if strength(a.dosage)==strength(m.dosage) and norm(a.forme)==norm(m.forme): same.append(a)
        else: other.append(a)
    return sorted(same,key=lambda a:(a.prix,a.nom)), sorted(other,key=lambda a:(a.nom,a.dosage,a.forme,a.prix))


def sort_meds(items, order):
    if order=='price': return sorted(items,key=lambda m:(m.prix,m.nom))
    if order=='unit': return sorted(items,key=lambda m:(unit_price(m) is None,unit_price(m) or Decimal(0),m.nom))
    return sorted(items,key=lambda m:(norm(m.nom),m.dosage,m.forme,m.prix))


def unit_price(m): return m.prix/m.unites if m.unites and norm(m.forme).startswith(('comprime','gelule','sachet','suppositoire')) else None

def money(p): return '—' if p is None else f'{p:.2f} DH'
def e(x): return escape(str(x),quote=True)
def url(**kwargs): return '/?'+urlencode(kwargs)
def label(m): return f'{m.nom} · {m.dosage} · {m.forme} · {m.conditionnement}'

CSS=''' :root{--teal:#087f8c;--deep:#075763;--bg:#f3f8fa;--ink:#18343b;--muted:#567078;--line:#dce9ec}*{box-sizing:border-box}body{margin:0;background:var(--bg);font-family:Arial,sans-serif;color:var(--ink);line-height:1.5}header{background:linear-gradient(120deg,#075763,#0b9aa2);color:white;padding:24px max(20px,calc((100% - 1150px)/2))}header h1{margin:0;font-size:30px}header p{margin:5px 0 0;color:#e0f7f5}main{max-width:1190px;margin:24px auto;padding:0 20px}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:20px}.stat,.panel{background:white;border:1px solid var(--line);border-radius:15px;padding:18px;box-shadow:0 5px 18px #163e4b0a}.stat strong{display:block;color:var(--deep);font-size:26px}.muted,.stat small{color:var(--muted);font-size:14px}nav{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}nav a,.button,button{display:inline-block;border:1px solid var(--line);background:white;color:var(--deep);padding:10px 15px;border-radius:9px;text-decoration:none;font-weight:bold;cursor:pointer;font-size:14px}nav a.active,.primary{background:var(--teal);color:white;border-color:var(--teal)}h2,h3{margin:0 0 8px}h3{margin-top:25px}label{display:block;font-weight:bold;font-size:14px;margin-bottom:5px}input,select{width:100%;padding:12px;border:1px solid #cbdde1;border-radius:9px;font-size:15px;background:white;color:var(--ink)}.filters{display:grid;grid-template-columns:2fr 1.2fr 1.2fr 1fr;gap:12px;margin:18px 0}.notice{background:#fff8e8;border:1px solid #f0dfb5;padding:13px;border-radius:10px;color:#72551c;font-size:14px;margin:15px 0}.ref{background:#f2faf9;border:1px solid #cce8e4;border-radius:12px;padding:16px;margin:16px 0}.price{font-weight:bold;white-space:nowrap;color:var(--deep)}.scroll{overflow-x:auto;margin-top:12px}table{width:100%;border-collapse:collapse;font-size:14px;min-width:760px}th,td{text-align:left;padding:12px 10px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);background:#f7fbfc;white-space:nowrap}td a{color:var(--deep)}.tag{background:#e5f6f2;color:#08745f;border-radius:12px;padding:3px 8px;font-size:12px}.actions{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.empty{padding:15px;background:#f3f8fa;border-radius:10px}footer{color:var(--muted);font-size:13px;margin:18px 0}footer a{color:var(--deep)}@media(max-width:750px){.stats{grid-template-columns:repeat(2,1fr)}.filters{grid-template-columns:1fr}main{padding:0 12px}.panel{padding:14px}} '''


def table(items, comparison=False, reference=None):
    if not items: return '<p class="empty">Aucune présentation trouvée dans cette base.</p>'
    out=['<div class="scroll"><table><thead><tr><th>Produit</th><th>Composition (DCI)</th><th>Dosage</th><th>Forme</th><th>Conditionnement</th><th>PPV</th><th>Prix / unité</th><th>Source</th>']
    if not comparison: out.append('<th>Comparer</th>')
    out.append('</tr></thead><tbody>')
    ids={key(m):i for i,m in enumerate(MEDS)}
    for m in items:
        note=' <span class="tag">Même marque</span>' if reference and norm(m.nom)==norm(reference.nom) else ''
        out.append(f'<tr><td><strong>{e(m.nom)}</strong>{note}</td><td>{e(m.molecule)}</td><td>{e(m.dosage)}</td><td>{e(m.forme)}</td><td>{e(m.conditionnement)}</td><td class="price">{money(m.prix)}</td><td>{money(unit_price(m))}</td><td><a href="{e(m.source)}" target="_blank" rel="noopener noreferrer">Fiche ↗</a></td>')
        if not comparison: out.append(f'<td><a class="button" href="{e(url(tab="compare", id=ids[key(m)]))}">Voir</a></td>')
        out.append('</tr>')
    return ''.join(out)+'</tbody></table></div>'


def select(name, options, value, title):
    return f'<label for="{name}">{e(title)}</label><select id="{name}" name="{name}">'+''.join(f'<option value="{e(k)}"'+(' selected' if str(k)==str(value) else '')+f'>{e(v)}</option>' for k,v in options)+'</select>'


def render(params):
    get=lambda k,d='':params.get(k,[d])[0]
    tab=get('tab','search'); tab=tab if tab in ('search','compare','database') else 'search'
    tabs=''.join(f'<a class="{"active" if k==tab else ""}" href="{e(url(tab=k))}">{v}</a>' for k,v in [('search','⌕ Recherche'),('compare','⇄ Comparaison'),('database','▤ Base de données')])
    brands=len({norm(m.nom) for m in MEDS}); dci=len({ingredients(m.molecule) for m in MEDS})
    stats=''.join(f'<div class="stat"><small>{a}</small><strong>{b}</strong></div>' for a,b in [('Présentations',len(MEDS)),('Marques',brands),('Compositions (DCI)',dci),('Devise','DH')])
    q=get('q'); mol=get('molecule'); f=get('forme'); order=get('sort','name')
    if tab=='compare':
        try: idx=int(get('id','0')); assert 0<=idx<len(MEDS)
        except (ValueError,AssertionError): idx=0
        m=MEDS[idx]; same,other=alternatives(m)
        opts=sorted(enumerate(MEDS),key=lambda x:norm(label(x[1])))
        body='<h2>Comparer les présentations</h2><p class="muted">Choisissez une présentation précise. Les conditionnements de la même marque sont inclus.</p><form method="get"><input type="hidden" name="tab" value="compare">'+select('id',[(i,label(a)) for i,a in opts],idx,'Médicament de référence')+'<div class="actions"><button class="primary">Comparer</button></div></form>'
        body+=f'<div class="ref"><strong>{e(m.nom)} · {e(m.dosage)}</strong><p>{e(m.molecule)} · {e(m.forme)} · {e(m.conditionnement)}</p><span class="price">{money(m.prix)}</span> · Prix/unité : {money(unit_price(m))} · <a href="{e(m.source)}" target="_blank" rel="noopener noreferrer">Source du prix</a></div>'
        body+='<h3>1. Même composition, même dosage et même forme ('+str(len(same))+')</h3><p class="muted">Correspondances selon les champs du catalogue, sans garantie de bioéquivalence. Tri par prix de boîte.</p>'+table(same,True,m)
        body+='<h3>2. Autres dosages ou formes de la même composition ('+str(len(other))+')</h3><p class="notice">Ces présentations ne sont pas des substituts directs. Ne changez jamais le dosage, la forme ou le traitement sans validation professionnelle.</p>'+table(other,True,m)
        partial=[a for a in MEDS if key(a)!=key(m) and ingredients(a.molecule)!=ingredients(m.molecule) and norm(a.nom)==norm(m.nom)]
        if partial: body+='<h3>3. Même marque, composition différente</h3><p class="notice">Produits distincts, non interchangeables.</p>'+table(partial,True,m)
    else:
        body=('<h2>Rechercher un médicament</h2><p class="muted">Nom, DCI, dosage, forme ou conditionnement. Les accents ne sont pas nécessaires.</p>' if tab=='search' else '<h2>Base de données</h2><p class="muted">Catalogue extensible de présentations et prix publics de vente publiés.</p>')
        body+=f'<form method="get"><input type="hidden" name="tab" value="{tab}"><div class="filters"><div><label for="q">Recherche</label><input id="q" name="q" value="{e(q)}" placeholder="Ex. Doliprane 500"></div><div>'
        body+=select('molecule',[('','Toutes')]+[(x,x) for x in sorted({m.molecule for m in MEDS})],mol,'Composition')+'</div><div>'+select('forme',[('','Toutes')]+[(x,x) for x in sorted({m.forme for m in MEDS})],f,'Forme')+'</div><div>'+select('sort',[('name','Nom'),('price','Prix de boîte'),('unit','Prix par unité')],order,'Trier par')+'</div></div><div class="actions"><button class="primary">Rechercher</button><a class="button" href="'+e(url(tab=tab))+'">Réinitialiser</a><a class="button" href="/catalogue.csv">Exporter CSV</a></div></form>'
        found=sort_meds(search_meds(q,mol,f),order)
        if tab=='search' and not any([q,mol,f]): body+='<p class="muted">Exemples : '+ ' · '.join(f'<a href="{e(url(q=x))}">{e(x)}</a>' for x in ['Doliprane','Dolostop','Omegen','Ibuprofène','Cétirizine','Megasfon'])+'</p>'
        body+=f'<h3>{len(found)} présentation(s)</h3>'+table(found)
    return '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SmartMed | Catalogue médicaments</title><style>'+CSS+'</style></head><body><header><h1>✚ SmartMed <small style="font-size:14px">2.0</small></h1><p>Rechercher • Comparer • Consulter les prix au Maroc</p></header><main><div class="stats">'+stats+'</div><nav>'+tabs+'</nav><div class="notice"><strong>Information, pas prescription.</strong> Prix publiés à titre indicatif, non actualisés en temps réel ; disponibilité et prix à confirmer en pharmacie. Aucune substitution automatique. Les antibiotiques nécessitent un avis médical et une prescription lorsque requise.</div><section class="panel">'+body+'</section><footer>Sources : fiches individuelles ou listes de <a href="https://medicament.ma/">Medicament.ma</a> et <a href="https://generique.medicament.ma/">Generique.ma</a> (consultées le 01/12/2026, données de dates variables). Prix par unité = prix de boîte / nombre d’unités, jamais une recommandation de dose.</footer></main></body></html>'


def csv_text():
    s=StringIO(); writer=csv.DictWriter(s,fieldnames=list(Medicine.__dataclass_fields__));writer.writeheader()
    writer.writerows(asdict(m) for m in MEDS);return s.getvalue()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        req=urlparse(self.path)
        if req.path=='/catalogue.csv':
            body=csv_text().encode('utf-8-sig'); typ='text/csv; charset=utf-8'
        elif req.path=='/': body=render(parse_qs(req.query)).encode('utf-8');typ='text/html; charset=utf-8'
        else: self.send_error(404);return
        self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(body)));self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'")
        if req.path=='/catalogue.csv': self.send_header('Content-Disposition','attachment; filename="smartmed_catalogue.csv"')
        self.end_headers();self.wfile.write(body)


def main():
    global MEDS
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8000);parser.add_argument('--data',help='CSV à fusionner au catalogue intégré');parser.add_argument('--no-browser',action='store_true')
    args=parser.parse_args()
    if args.data: MEDS=load_csv(args.data)
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    address=f'http://127.0.0.1:{server.server_port}'
    print(f'SmartMed : {len(MEDS)} présentations. Ouvrir {address} (Ctrl+C pour arrêter).',flush=True)
    if not args.no_browser: webbrowser.open(address)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=='__main__': main()
