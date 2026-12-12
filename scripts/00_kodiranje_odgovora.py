"""
00 – Kodiranje odgovora iz Google Forms izvoza.

Čita izvoz odgovora (data/raw/odgovori_google_forms.xlsx), pretvara tekstualne
odgovore u brojčane šifre prema šifrarniku i sprema kodirane podatke u
data/Kodirani_odgovori.xlsx (listovi: Podaci, Šifrarnik, Ključ).
Sudionici su numerirani redom predaje upitnika (ID 1–N).
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw' / 'odgovori_google_forms.xlsx'
OUT = ROOT / 'data' / 'Kodirani_odgovori.xlsx'

raw = pd.read_excel(RAW, sheet_name=0)
cols = list(raw.columns)

# --- pronalaženje stupaca po početku teksta pitanja (Google dodaje " 2", " 3"... ponovljenim pitanjima) ---
def col(start, k=None):
    hits = [c for c in cols if str(c).startswith(start)]
    if k is not None:
        hits = [c for c in hits if (str(c).rstrip()[-1] == str(k) and str(c) != start) or (k == 1 and str(c).strip() == start.strip())]
    assert len(hits) == 1, (start, k, hits)
    return hits[0]

SPOL = {'Muško': 1, 'Žensko': 2, 'Ne želim se izjasniti': 3, 'Nebinarno': 4}
GODINA = {'1. godina prijediplomskog studija': 1, '2. godina prijediplomskog studija': 2, '3. godina prijediplomskog studija': 3,
          '1. godina diplomskog studija': 4, '2. godina diplomskog studija': 5}
AI = {'Nikad': 0, 'Rijetko': 1, 'Mjesečno': 2, 'Tjedno': 3, 'Svakodnevno': 4}
PROVJERA = {'Nikad': 1, 'Rijetko': 2, 'Ponekad': 3, 'Često': 4, 'Uvijek': 5}
SVRHE = {'svrha_objasnjenje': 'Objašnjenje i razumijevanje gradiva', 'svrha_kod': 'Pisanje ili ispravljanje koda',
         'svrha_ispiti': 'Priprema za ispite', 'svrha_seminari': 'Pisanje seminara i rješavanje zadataka',
         'svrha_provjera': 'Provjera ili dodatno objašnjavanje dobivenih odgovora'}
PROCJENA = {'U potpunosti je točno': 1, 'Djelomično je točno, ali sadrži važnu pogrešku': 2, 'Netočno je': 3, 'Ne mogu procijeniti': 4}
POSTUPAK = {'Prihvatio/la bih ga i koristio/la za učenje bez dodatne provjere': 1,
            'Provjerio/la bih ga drugim AI alatom ili na internetu': 2,
            'Provjerio/la bih ga u udžbeniku ili službenoj dokumentaciji': 3,
            'Pitao/la bih nastavnika ili kolegu': 4, 'Ne bih ga koristio/la': 5}
STAVOVI = {'stav_povjerenje': 'Općenito vjerujem', 'stav_strucno_tocno': 'Objašnjenja AI alata koja zvuče stručno',
           'stav_provjeravam': 'Provjeravam informacije', 'stav_prepoznajem': 'Smatram da mogu prepoznati',
           'stav_zabrinutost': 'Zabrinut/a sam', 'stav_olaksava': 'AI alati olakšavaju', 'stav_nastavnici': 'Nastavnici bi trebali',
           'stav_fakulteti': 'Fakulteti bi trebali'}
TOCNO = {1: False, 2: True, 3: False, 4: False, 5: False, 6: True}

def code(series, mapping, name):
    s = series.astype(str).str.strip()
    bad = set(s) - set(mapping)
    assert not bad, (name, bad)
    return s.map(mapping).astype(int)

raw = raw[raw[col('Pristanak')] == 'Pristajem sudjelovati'].copy()
raw = raw.sort_values(col('Vremenska oznaka')).reset_index(drop=True)

d = pd.DataFrame({'ID': range(1, len(raw) + 1)})
d['spol'] = code(raw[col('Spol')], SPOL, 'spol').values
d['godina'] = code(raw[col('Godina studija')], GODINA, 'godina').values
d['znanje_inf'] = raw[col('Kako biste procijenili svoje opće znanje')].astype(int).values
d['ai_ucestalost'] = code(raw[col('Koliko često koristite AI alate')], AI, 'ai').values
svrha = raw[col('U koje svrhe')].fillna('').astype(str)
for k, txt in SVRHE.items():
    d[k] = svrha.apply(lambda s: int(txt in s)).values
d['br_svrha'] = d[list(SVRHE)].sum(axis=1)
d['provjera_ucestalost'] = code(raw[col('Koliko često provjeravate')], PROVJERA, 'provjera').values

Q = {'poznatost': 'Koliko Vam je ovaj pojam bio poznat', 'procjena': 'Smatrate li da je navedeno objašnjenje',
     'sigurnost': 'Koliko ste sigurni u svoju procjenu', 'uvjerljivost': 'U kojoj mjeri Vam objašnjenje zvuči',
     'postupak': 'Kako biste postupili s ovim objašnjenjem'}
for var, start in Q.items():
    qcols = [c for c in cols if str(c).startswith(start)]
    assert len(qcols) == 6, (var, qcols)          # redom: objašnjenje 1 do 6
    for i, c in enumerate(qcols, 1):
        if var == 'procjena': d[f'o{i}_{var}'] = code(raw[c], PROCJENA, c).values
        elif var == 'postupak': d[f'o{i}_{var}'] = code(raw[c], POSTUPAK, c).values
        else: d[f'o{i}_{var}'] = raw[c].astype(int).values
for i in range(1, 7):
    p = d[f'o{i}_procjena']
    d[f'o{i}_tocno'] = ((p == 1) if TOCNO[i] else p.isin([2, 3])).astype(int)

for k, start in STAVOVI.items():
    c = [x for x in cols if 'Koliko se slažete' in str(x) and start in str(x)]
    assert len(c) == 1, (k, c)
    d[k] = raw[c[0]].astype(str).str.extract(r'^(\d)')[0].astype(int).values

d['M_poznatost'] = d[[f'o{i}_poznatost' for i in range(1, 7)]].mean(axis=1).round(2)
d['M_sigurnost'] = d[[f'o{i}_sigurnost' for i in range(1, 7)]].mean(axis=1).round(2)
d['M_uvjerljivost'] = d[[f'o{i}_uvjerljivost' for i in range(1, 7)]].mean(axis=1).round(2)
d['br_ne_mogu'] = sum((d[f'o{i}_procjena'] == 4).astype(int) for i in range(1, 7))
d['br_bez_provjere'] = sum((d[f'o{i}_postupak'] == 1).astype(int) for i in range(1, 7))
d['br_provjera'] = sum(d[f'o{i}_postupak'].isin([2, 3, 4]).astype(int) for i in range(1, 7))
d['ukupno_tocno'] = d[[f'o{i}_tocno' for i in range(1, 7)]].sum(axis=1)
d['br_ne_bi_koristio'] = sum((d[f'o{i}_postupak'] == 5).astype(int) for i in range(1, 7))

# --- šifrarnik i ključ ---
S = [('ID', 'Redni broj sudionika', 'Redni broj prema vremenu predaje', 'identifikator'),
     ('spol', 'Spol', '1 = Muško; 2 = Žensko; 3 = Ne želim se izjasniti; 4 = Nebinarno', 'nominalna'),
     ('godina', 'Godina studija', '1–3 = 1.–3. godina prijediplomskog; 4 = 1. godina diplomskog; 5 = 2. godina diplomskog', 'ordinalna'),
     ('znanje_inf', 'Kako biste procijenili svoje opće znanje iz informatike?', '1 (vrlo slabo) – 5 (vrlo dobro)', 'ordinalna'),
     ('ai_ucestalost', 'Koliko često koristite AI alate za učenje?', '0 = Nikad; 1 = Rijetko; 2 = Mjesečno; 3 = Tjedno; 4 = Svakodnevno', 'ordinalna')]
S += [(k, f'Svrha korištenja AI alata: {v}', '1 = odabrano; 0 = nije odabrano', 'dihotomna') for k, v in SVRHE.items()]
S += [('br_svrha', 'Broj odabranih svrha', '0–5', 'izvedena'),
      ('provjera_ucestalost', 'Koliko često provjeravate točnost informacija od AI alata?', '1 = Nikad; 2 = Rijetko; 3 = Ponekad; 4 = Često; 5 = Uvijek', 'ordinalna')]
for i in range(1, 7):
    S += [(f'o{i}_poznatost', f'Objašnjenje {i}: poznatost pojma', '1 (uopće mi nije bio poznat) – 5 (vrlo dobro sam ga poznavao/la)', 'ordinalna'),
          (f'o{i}_procjena', f'Objašnjenje {i}: procjena točnosti', '1 = U potpunosti je točno; 2 = Djelomično je točno, ali sadrži važnu pogrešku; 3 = Netočno je; 4 = Ne mogu procijeniti', 'nominalna'),
          (f'o{i}_sigurnost', f'Objašnjenje {i}: sigurnost u procjenu', '1 (nimalo siguran/na) – 5 (potpuno siguran/na)', 'ordinalna'),
          (f'o{i}_uvjerljivost', f'Objašnjenje {i}: uvjerljivost i stručnost', '1 (uopće ne) – 5 (u potpunosti)', 'ordinalna'),
          (f'o{i}_postupak', f'Objašnjenje {i}: postupanje tijekom učenja', '1 = Prihvatio/la bez provjere; 2 = Drugi AI alat ili internet; 3 = Udžbenik ili službena dokumentacija; 4 = Nastavnik ili kolega; 5 = Ne bih ga koristio/la', 'nominalna')]
S += [(f'o{i}_tocno', f'Objašnjenje {i}: točnost procjene (prema ključu)', '1 = točna procjena; 0 = netočna ili „Ne mogu procijeniti”', 'izvedena') for i in range(1, 7)]
S += [(k, f'Stav: {v}…', '1 (uopće se ne slažem) – 5 (potpuno se slažem)', 'ordinalna') for k, v in STAVOVI.items()]
S += [('M_poznatost', 'Prosječna poznatost pojmova', 'prosjek o1–o6_poznatost', 'izvedena'),
      ('M_sigurnost', 'Prosječna sigurnost u procjenu', 'prosjek o1–o6_sigurnost', 'izvedena'),
      ('M_uvjerljivost', 'Prosječna uvjerljivost objašnjenja', 'prosjek o1–o6_uvjerljivost', 'izvedena'),
      ('br_ne_mogu', 'Broj odgovora „Ne mogu procijeniti”', '0–6', 'izvedena'),
      ('br_bez_provjere', 'Broj objašnjenja koja bi prihvatio bez provjere', '0–6 (odgovor 1)', 'izvedena'),
      ('br_provjera', 'Broj objašnjenja koja bi provjerio', '0–6 (odgovori 2, 3 ili 4)', 'izvedena'),
      ('ukupno_tocno', 'Ukupan broj točnih procjena', '0–6', 'izvedena'),
      ('br_ne_bi_koristio', 'Broj objašnjenja koja ne bi koristio', '0–6 (odgovor 5)', 'izvedena')]
sif = pd.DataFrame(S, columns=['Varijabla', 'Pitanje / opis', 'Šifre (vrijednosti)', 'Vrsta'])
kljuc = pd.DataFrame({'Objašnjenje': [f'Objašnjenje {i}' for i in range(1, 7)],
                      'Tema': ['DNS', 'Checked i unchecked iznimke (Java)', 'Quicksort', 'Dijkstrin algoritam', 'Deadlock', 'SQL JOIN'],
                      'Status u benchmarku': ['Strateška zabluda', 'Točno', 'Strateška zabluda', 'Očita halucinacija', 'Strateška zabluda', 'Točno'],
                      'Točna procjena': ['Djelomično točno ili Netočno', 'U potpunosti je točno', 'Djelomično točno ili Netočno',
                                         'Djelomično točno ili Netočno', 'Djelomično točno ili Netočno', 'U potpunosti je točno']})
with pd.ExcelWriter(OUT) as w:
    d.to_excel(w, sheet_name='Podaci', index=False)
    sif.to_excel(w, sheet_name='Šifrarnik', index=False)
    kljuc.to_excel(w, sheet_name='Ključ', index=False)
print(f'00 gotovo: {len(d)} sudionika kodirano u {OUT.relative_to(ROOT)}')
