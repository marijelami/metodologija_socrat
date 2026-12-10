"""
04 – Deskriptivna statistika, korelacijska matrica i izvoz podataka.

Izlaz: results/deskriptiva.json, results/podaci_siroki_format.csv,
results/podaci_dugi_format.csv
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
D = pd.read_csv(RES / 'izvedeno2.csv')
V = [('znanje_inf','Samoprocjena znanja iz informatike (1–5)'),('ai_ucestalost','Učestalost korištenja AI alata (0–4)'),
     ('provjera_ucestalost','Učestalost provjere informacija (1–5)'),('br_svrha','Broj svrha korištenja AI-ja (0–5)'),
     ('ukupno','Ukupno točnih procjena (0–6)'),('otkrivene','Otkrivene pogreške (0–4)'),('tocna_prep','Prepoznata točna objašnjenja (0–2)'),
     ('ne_mogu','Odgovori „Ne mogu procijeniti” (0–6)'),('M_pozn','Prosječna poznatost pojmova (1–5)'),('M_sig','Prosječna sigurnost (1–5)'),
     ('M_uvj','Prosječna uvjerljivost (1–5)'),('bez_prov','Prihvaćeno bez provjere (0–6)'),('prov','Provjereno (0–6)'),('ne_koristi','Ne bi koristio/la (0–6)'),
     ('dprime','Osjetljivost d′'),('c','Kriterij c')]
out={'desc':[]}
for c,l in V:
    x=D[c]; sw=stats.shapiro(x)
    out['desc'].append(dict(var=c,lab=l,N=int(x.notna().sum()),M=x.mean(),SD=x.std(),SE=x.std()/np.sqrt(len(x)),Md=float(x.median()),
        min=float(x.min()),max=float(x.max()),skew=float(stats.skew(x,bias=False)),kurt=float(stats.kurtosis(x,bias=False)),W=float(sw.statistic),p=float(sw.pvalue)))
items={1:'DNS',2:'Iznimke (Java)',3:'Quicksort',4:'Dijkstrin algoritam',5:'Deadlock',6:'SQL JOIN'}
out['items']=[]
for i,t in items.items():
    r=dict(i=i,tema=t)
    for k in ['poznatost','sigurnost','uvjerljivost']:
        x=D[f'o{i}_{k}']; r[k]=[x.mean(),x.std(),float(x.median())]
    out['items'].append(r)
M=[('znanje_inf','Samoprocjena znanja'),('ai_ucestalost','Učestalost korištenja AI-ja'),('provjera_ucestalost','Učestalost provjere'),
   ('M_pozn','Poznatost pojmova'),('M_sig','Sigurnost'),('M_uvj','Uvjerljivost'),('ukupno','Ukupno točnih'),('otkrivene','Otkrivene pogreške'),('ne_mogu','„Ne mogu procijeniti”')]
mat=[]
for a,_ in M:
    row=[]
    for b,_ in M:
        r,p=stats.spearmanr(D[a],D[b]); row.append([r,p])
    mat.append(row)
out['mat_labels']=[l for _,l in M]; out['mat']=mat
json.dump(out,open(RES / 'deskriptiva.json','w'),ensure_ascii=False,indent=1)
# Izvoz podataka (široki i dugi format)
keep=['ID','spol','godina','znanje_inf','ai_ucestalost','provjera_ucestalost','br_svrha']+[c for c in D.columns if c.startswith('svrha_')]+\
     [f'o{i}_{k}' for i in range(1,7) for k in ['poznatost','procjena','sigurnost','uvjerljivost','postupak']]+[f't{i}' for i in range(1,7)]+\
     [c for c in D.columns if c.startswith('stav_')]+['ukupno','otkrivene','tocna_prep','ne_mogu','M_pozn','M_sig','M_uvj','bez_prov','prov','ne_koristi','fa_n','dprime','c']
J=D[keep].copy(); J['ai_svakodnevno']=(J.ai_ucestalost==4).astype(int); J['studij']=np.where(J.godina<=3,1,2)
J=J.rename(columns={f't{i}':f'o{i}_tocno' for i in range(1,7)})
J.round(4).to_csv(RES / 'podaci_siroki_format.csv',index=False)
L=pd.read_csv(RES / 'long.csv'); L.to_csv(RES / 'podaci_dugi_format.csv',index=False)
print('04 gotovo: results/deskriptiva.json, results/podaci_siroki_format.csv, results/podaci_dugi_format.csv')
