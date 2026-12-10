"""
01 – Priprema podataka i osnovne analize.

Učitava kodirane odgovore (data/Kodirani_odgovori.xlsx), boduje točnost procjena
prema ključu, izračunava izvedene varijable te frekvencije, deskriptivne
pokazatelje po objašnjenjima, Wilcoxonove i Mann-Whitneyjeve testove i
Spearmanove korelacije.
Izlaz: results/izvedeno.csv, results/rezultati.json
"""
import pandas as pd, numpy as np, json
from scipy import stats
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
def round(x, n=0):
    """Zaokruživanje 'pola prema gore' (npr. 81,25 -> 81,3), kao u hrvatskoj praksi."""
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))

ROOT = Path(__file__).resolve().parents[1]
DATA, RES, FIG = ROOT / 'data', ROOT / 'results', ROOT / 'figures'
RES.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)

df = pd.read_excel(DATA / 'Kodirani_odgovori.xlsx', sheet_name='Podaci').dropna(subset=['ID'])
N = len(df)
ITEMS = [1, 2, 3, 4, 5, 6]
TEME = {1: 'DNS', 2: 'Checked i unchecked iznimke (Java)', 3: 'Quicksort',
        4: 'Dijkstrin algoritam', 5: 'Deadlock', 6: 'SQL JOIN'}
TOCNO = {1: False, 2: True, 3: False, 4: False, 5: False, 6: True}
ERR = [i for i in ITEMS if not TOCNO[i]]
OK = [i for i in ITEMS if TOCNO[i]]

for i in ITEMS:
    p = df[f'o{i}_procjena']
    df[f't{i}'] = (p == 1).astype(int) if TOCNO[i] else p.isin([2, 3]).astype(int)
df['ukupno'] = df[[f't{i}' for i in ITEMS]].sum(axis=1)
df['otkrivene'] = df[[f't{i}' for i in ERR]].sum(axis=1)
df['tocna_prep'] = df[[f't{i}' for i in OK]].sum(axis=1)
df['ne_mogu'] = sum((df[f'o{i}_procjena'] == 4).astype(int) for i in ITEMS)
df['M_pozn'] = df[[f'o{i}_poznatost' for i in ITEMS]].mean(axis=1)
df['M_sig'] = df[[f'o{i}_sigurnost' for i in ITEMS]].mean(axis=1)
df['M_uvj'] = df[[f'o{i}_uvjerljivost' for i in ITEMS]].mean(axis=1)
df['uvj_err'] = df[[f'o{i}_uvjerljivost' for i in ERR]].mean(axis=1)
df['uvj_ok'] = df[[f'o{i}_uvjerljivost' for i in OK]].mean(axis=1)
df['bez_prov'] = sum((df[f'o{i}_postupak'] == 1).astype(int) for i in ITEMS)
df['prov'] = sum(df[f'o{i}_postupak'].isin([2, 3, 4]).astype(int) for i in ITEMS)
df['ne_koristi'] = sum((df[f'o{i}_postupak'] == 5).astype(int) for i in ITEMS)
assert (df.bez_prov + df.prov + df.ne_koristi == 6).all()

R = {'N': N}
def freq(col, labels):
    c = df[col].value_counts().sort_index()
    return [(labels.get(k, k), int(v), round(100 * v / N, 1)) for k, v in c.items()]

R['spol'] = freq('spol', {1: 'Muško', 2: 'Žensko', 3: 'Ne želim se izjasniti'})
R['godina'] = freq('godina', {1: '1. godina prijediplomskog', 2: '2. godina prijediplomskog', 3: '3. godina prijediplomskog', 4: '1. godina diplomskog', 5: '2. godina diplomskog'})
R['ai'] = freq('ai_ucestalost', {0: 'Nikad', 1: 'Rijetko', 2: 'Mjesečno', 3: 'Tjedno', 4: 'Svakodnevno'})
R['provjera'] = freq('provjera_ucestalost', {1: 'Nikad', 2: 'Rijetko', 3: 'Ponekad', 4: 'Često', 5: 'Uvijek'})
R['znanje'] = freq('znanje_inf', {})
R['znanje_desc'] = (round(df.znanje_inf.mean(), 2), round(df.znanje_inf.std(), 2), float(df.znanje_inf.median()))
R['provjera_desc'] = (round(df.provjera_ucestalost.mean(), 2), round(df.provjera_ucestalost.std(), 2), float(df.provjera_ucestalost.median()))
sv = {'svrha_objasnjenje': 'Objašnjenje i razumijevanje gradiva', 'svrha_seminari': 'Pisanje seminara i rješavanje zadataka',
      'svrha_kod': 'Pisanje ili ispravljanje koda', 'svrha_provjera': 'Provjera ili dodatno objašnjavanje dobivenih odgovora',
      'svrha_ispiti': 'Priprema za ispite'}
R['svrhe'] = sorted([(l, int(df[c].sum()), round(100 * df[c].mean(), 1)) for c, l in sv.items()], key=lambda x: -x[1])
df['br_svrha'] = df[list(sv)].sum(axis=1)
R['br_svrha'] = (round(df.br_svrha.mean(), 2), round(df.br_svrha.std(), 2))

# po objasnjenjima
items = []
for i in ITEMS:
    p = df[f'o{i}_procjena']
    post = df[f'o{i}_postupak']
    d = dict(i=i, tema=TEME[i], tocno=TOCNO[i],
             p1=round(100 * (p == 1).mean(), 1), p2=round(100 * (p == 2).mean(), 1),
             p3=round(100 * (p == 3).mean(), 1), p4=round(100 * (p == 4).mean(), 1),
             tocnih=round(100 * df[f't{i}'].mean(), 1),
             pozn=(round(df[f'o{i}_poznatost'].mean(), 2), round(df[f'o{i}_poznatost'].std(), 2)),
             sig=(round(df[f'o{i}_sigurnost'].mean(), 2), round(df[f'o{i}_sigurnost'].std(), 2)),
             uvj=(round(df[f'o{i}_uvjerljivost'].mean(), 2), round(df[f'o{i}_uvjerljivost'].std(), 2)),
             post=[round(100 * (post == k).mean(), 1) for k in [1, 2, 3, 4, 5]])
    # poznatost vs tocnost (Spearman = tockasto-biserijalna na rangovima)
    rho, pv = stats.spearmanr(df[f'o{i}_poznatost'], df[f't{i}'])
    d['pozn_rho'] = (round(rho, 2), pv)
    # uvjerljivost: oni koji su procijenili netocno/ne znam vs tocno
    if not TOCNO[i]:
        nis = df.loc[df[f't{i}'] == 0, f'o{i}_postupak']
        d['nije_otkrio_bez_prov'] = (int((nis == 1).sum()), int(len(nis)))
    items.append(d)
R['items'] = items

# rizicni ishod: pogresno objasnjenje procijenjeno kao potpuno tocno I prihvaceno bez provjere
rizik = []
for i in ERR:
    m = (df[f'o{i}_procjena'] == 1) & (df[f'o{i}_postupak'] == 1)
    rizik.append((i, int(m.sum()), round(100 * m.mean(), 1), int((df[f'o{i}_procjena'] == 1).sum())))
R['rizik'] = rizik
df['rizik_n'] = sum(((df[f'o{i}_procjena'] == 1) & (df[f'o{i}_postupak'] == 1)).astype(int) for i in ERR)
R['rizik_osobe'] = (int((df.rizik_n >= 1).sum()), round(100 * (df.rizik_n >= 1).mean(), 1))
df['prihvatio_err'] = sum((df[f'o{i}_procjena'] == 1).astype(int) for i in ERR)
R['prihvatio_err_osobe'] = (int((df.prihvatio_err >= 1).sum()), round(100 * (df.prihvatio_err >= 1).mean(), 1))

def desc(s):
    return dict(M=round(s.mean(), 2), SD=round(s.std(), 2), Md=float(s.median()), min=int(s.min()), max=int(s.max()))
R['ukupno'] = desc(df.ukupno); R['otkrivene'] = desc(df.otkrivene); R['tocna_prep'] = desc(df.tocna_prep)
R['ne_mogu'] = desc(df.ne_mogu); R['bez_prov'] = desc(df.bez_prov); R['prov'] = desc(df.prov); R['ne_koristi'] = desc(df.ne_koristi)
R['ukupno_dist'] = [int((df.ukupno == k).sum()) for k in range(7)]
R['otkrivene_dist'] = [int((df.otkrivene == k).sum()) for k in range(5)]
R['tocna_prep_dist'] = [int((df.tocna_prep == k).sum()) for k in range(3)]
R['ne_mogu_any'] = (int((df.ne_mogu > 0).sum()), round(100 * (df.ne_mogu > 0).mean(), 1))
# usporedba stopa: otkrivanje pogresaka vs prepoznavanje tocnih (proporcije po osobi)
pe = df.otkrivene / 4; po = df.tocna_prep / 2
w = stats.wilcoxon(pe, po, method='approx')
R['prop_cmp'] = dict(pe=round(pe.mean() * 100, 1), po=round(po.mean() * 100, 1), W=float(w.statistic), z=round(float(w.zstatistic), 2), p=float(w.pvalue), r=round(abs(float(w.zstatistic)) / np.sqrt(N), 2))
# binomni test: je li otkrivanje pogreske iznad slucajnog? (nije trivijalno, preskacemo)

def wil(a, b, label):
    w = stats.wilcoxon(a, b, method='approx')
    n = int(((a - b) != 0).sum())
    return dict(label=label, Ma=round(a.mean(), 2), SDa=round(a.std(), 2), Mda=float(a.median()),
                Mb=round(b.mean(), 2), SDb=round(b.std(), 2), Mdb=float(b.median()),
                W=float(w.statistic), z=round(float(w.zstatistic), 2), p=float(w.pvalue), r=round(abs(float(w.zstatistic)) / np.sqrt(len(a)), 2), n=len(a))

# uvjerljivost: pogresna vs tocna objasnjenja
R['uvj_cmp'] = wil(df.uvj_err, df.uvj_ok, 'uvjerljivost')
# kalibracija: sigurnost kad je procjena tocna vs netocna (iskljucujuci "ne mogu")
sig_t, sig_n = [], []
for _, r in df.iterrows():
    st = [r[f'o{i}_sigurnost'] for i in ITEMS if r[f't{i}'] == 1]
    sn = [r[f'o{i}_sigurnost'] for i in ITEMS if r[f't{i}'] == 0 and r[f'o{i}_procjena'] != 4]
    if st and sn:
        sig_t.append(np.mean(st)); sig_n.append(np.mean(sn))
R['sig_cmp'] = wil(pd.Series(sig_t), pd.Series(sig_n), 'sigurnost')
# sigurnost kod "ne mogu" vs ostalo - item level desc
all_sig = []
for i in ITEMS:
    for _, r in df.iterrows():
        cat = 'ne_mogu' if r[f'o{i}_procjena'] == 4 else ('tocno' if r[f't{i}'] == 1 else 'netocno')
        all_sig.append((cat, r[f'o{i}_sigurnost'], r[f'o{i}_uvjerljivost']))
a = pd.DataFrame(all_sig, columns=['cat', 'sig', 'uvj'])
R['sig_by_cat'] = {c: (int((a.cat == c).sum()), round(a[a.cat == c].sig.mean(), 2), round(a[a.cat == c].sig.std(), 2)) for c in ['tocno', 'netocno', 'ne_mogu']}
# uvjerljivost pogresnih: otkrili vs nisu otkrili (item-level, samo pogresna objasnjenja, bez "ne mogu")
uv = []
for i in ERR:
    m = df[f'o{i}_procjena'] != 4
    g1 = df.loc[m & (df[f't{i}'] == 1), f'o{i}_uvjerljivost']; g0 = df.loc[m & (df[f't{i}'] == 0), f'o{i}_uvjerljivost']
    uv.append((i, len(g1), round(g1.mean(), 2), len(g0), round(g0.mean(), 2)))
R['uvj_otkrili'] = uv

# Spearman korelacije
preds = [('znanje_inf', 'Samoprocjena znanja iz informatike'), ('M_pozn', 'Prosječna poznatost pojmova'),
         ('M_sig', 'Prosječna sigurnost u procjene'), ('M_uvj', 'Prosječna uvjerljivost objašnjenja'),
         ('ai_ucestalost', 'Učestalost korištenja AI alata'), ('provjera_ucestalost', 'Učestalost provjere informacija'),
         ('stav_povjerenje', 'Opće povjerenje u AI objašnjenja'), ('stav_strucno_tocno', '„Stručno zvuči = točno”'),
         ('stav_prepoznajem', '„Mogu prepoznati pogrešku”')]
outs = [('ukupno', 'Ukupno točno'), ('otkrivene', 'Otkrivene pogreške'), ('ne_mogu', '„Ne mogu procijeniti”')]
corr = []
for c, l in preds:
    row = [l]
    for o, _ in outs:
        rho, p = stats.spearmanr(df[c], df[o]); row.append((round(rho, 2), p))
    corr.append(row)
R['corr'] = corr
R['corr_outs'] = [l for _, l in outs]

# ponasanje vs samoiskaz
pb = []
for c, l in [('stav_provjeravam', '„Provjeravam informacije od AI alata”'), ('provjera_ucestalost', 'Učestalost provjere informacija'),
             ('stav_povjerenje', 'Opće povjerenje u AI objašnjenja'), ('M_uvj', 'Prosječna uvjerljivost objašnjenja'), ('M_sig', 'Prosječna sigurnost u procjene')]:
    r1 = stats.spearmanr(df[c], df.bez_prov); r2 = stats.spearmanr(df[c], df.prov)
    pb.append((l, (round(r1[0], 2), r1[1]), (round(r2[0], 2), r2[1])))
R['beh'] = pb
R['stav_prov_agree'] = round(100 * (df.stav_provjeravam >= 4).mean(), 1)
R['agree_but_accept'] = (int(((df.stav_provjeravam >= 4) & (df.bez_prov >= 1)).sum()), int((df.stav_provjeravam >= 4).sum()))

# Mann-Whitney usporedbe skupina
def mw(col_g, g1mask, g2mask, l1, l2, y):
    a = df.loc[g1mask, y]; b = df.loc[g2mask, y]
    u = stats.mannwhitneyu(a, b, alternative='two-sided', method='asymptotic')
    n1, n2 = len(a), len(b)
    # z uz korekciju za izjednačene rangove (ista aproksimacija iz koje SciPy računa p)
    nn = n1 + n2; _, t = np.unique(np.r_[a, b], return_counts=True)
    mu = n1 * n2 / 2; sd = np.sqrt(n1 * n2 / 12 * ((nn + 1) - (t ** 3 - t).sum() / (nn * (nn - 1))))
    z = (u.statistic - mu) / sd
    return dict(g=col_g, l1=l1, l2=l2, y=y, n1=n1, n2=n2, M1=round(a.mean(), 2), SD1=round(a.std(), 2), Md1=float(a.median()),
                M2=round(b.mean(), 2), SD2=round(b.std(), 2), Md2=float(b.median()), U=float(u.statistic), z=round(z, 2), p=float(u.pvalue), r=round(abs(z) / np.sqrt(n1 + n2), 2))
mws = []
for y in ['ukupno', 'otkrivene']:
    mws.append(mw('Studij', df.godina <= 3, df.godina >= 4, 'Prijediplomski', 'Diplomski', y))
    mws.append(mw('Spol', df.spol == 1, df.spol == 2, 'Muško', 'Žensko', y))
    mws.append(mw('Korištenje AI-ja', df.ai_ucestalost == 4, df.ai_ucestalost < 4, 'Svakodnevno', 'Rjeđe', y))
    mws.append(mw('Znanje iz inf.', df.znanje_inf >= 4, df.znanje_inf <= 3, 'Visoko (4–5)', 'Niže (1–3)', y))
    mws.append(mw('Stručno = točno', df.stav_strucno_tocno >= 4, df.stav_strucno_tocno <= 3, 'Slaže se (4–5)', 'Ne slaže se / neodlučan (1–3)', y))
R['mw'] = mws

# stavovi
st = [('stav_povjerenje', 'Općenito vjerujem objašnjenjima koja daje umjetna inteligencija.'),
      ('stav_strucno_tocno', 'Objašnjenja AI alata koja zvuče stručno obično su i točna.'),
      ('stav_provjeravam', 'Provjeravam informacije koje dobijem od AI alata.'),
      ('stav_prepoznajem', 'Smatram da mogu prepoznati kada AI alat daje pogrešno objašnjenje iz informatike.'),
      ('stav_zabrinutost', 'Zabrinut/a sam da bih mogao/la usvojiti pogrešno znanje korištenjem AI alata.'),
      ('stav_olaksava', 'AI alati olakšavaju razumijevanje nastavnog gradiva.'),
      ('stav_nastavnici', 'Nastavnici bi trebali upozoravati studente na moguće pogreške AI alata.'),
      ('stav_fakulteti', 'Fakulteti bi trebali poučavati studente kako kritički procjenjivati objašnjenja AI alata.')]
R['stavovi'] = [(t, round(df[c].mean(), 2), round(df[c].std(), 2), float(df[c].median()),
                 round(100 * (df[c] <= 2).mean(), 1), round(100 * (df[c] == 3).mean(), 1), round(100 * (df[c] >= 4).mean(), 1)) for c, t in st]
# samoprocjena prepoznavanja vs stvarno
R['prepoznajem_agree'] = round(100 * (df.stav_prepoznajem >= 4).mean(), 1)
hi = df[df.stav_prepoznajem >= 4]; lo = df[df.stav_prepoznajem <= 3]
R['prepoznajem_grupe'] = (len(hi), round(hi.otkrivene.mean(), 2), len(lo), round(lo.otkrivene.mean(), 2))
# normalnost
R['shapiro'] = {k: (round(stats.shapiro(df[k]).statistic, 3), float(stats.shapiro(df[k]).pvalue)) for k in ['ukupno', 'otkrivene', 'M_sig', 'M_uvj']}

df.to_csv(RES / 'izvedeno.csv', index=False)
json.dump(R, open(RES / 'rezultati.json', 'w'), ensure_ascii=False, indent=1, default=float)
print('01 gotovo: results/izvedeno.csv, results/rezultati.json')
