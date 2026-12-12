"""
05 – Dodatne analize navedene u tekstu rada.

1. Analiza osjetljivosti bez sudionika koji su svih šest objašnjenja procijenili
   istim odgovorom (jednolično odgovaranje).
2. Povezanost uvjerenja „stručno zvuči = točno” s poznatošću pojmova.
3. Usporedba broja otkrivenih pogrešaka prema slaganju s tom tvrdnjom (Slika 7).

Ulaz: results/izvedeno2.csv; izlaz: results/dodatne_analize.json
"""
import json
import numpy as np
import pandas as pd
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
out = {}

# 1. Analiza osjetljivosti bez jednoličnih odgovora na procjenama točnosti
proc = [f'o{i}_procjena' for i in range(1, 7)]
jednolicni = D.loc[D[proc].nunique(axis=1) == 1, 'ID'].astype(int).tolist()
E = D[~D.ID.isin(jednolicni)]
out['jednolicni_ID'] = jednolicni
out['bez_jednolicnih'] = dict(
    n=len(E),
    ukupno_M=E.ukupno.mean(), otkrivene_M=E.otkrivene.mean(),
    dprime_M=E.dprime.mean(), dprime_p=stats.wilcoxon(E.dprime).pvalue,
    c_M=E.c.mean(), c_p=stats.wilcoxon(E.c).pvalue,
    rho_strucno_otkrivene=stats.spearmanr(E.stav_strucno_tocno, E.otkrivene)[0],
)

# 2. "Stručno zvuči = točno" i poznatost pojmova
r, p = stats.spearmanr(D.stav_strucno_tocno, D.M_pozn)
out['strucno_poznatost'] = dict(rho=r, p=p)

# 3. Otkrivene pogreške prema slaganju s tvrdnjom (4–5 nasuprot 1–3)
g = D.stav_strucno_tocno >= 4
a, b = D.loc[g, 'otkrivene'], D.loc[~g, 'otkrivene']
u = stats.mannwhitneyu(a, b, alternative='two-sided', method='asymptotic')
n1, n2 = len(a), len(b)
# z uz korekciju za izjednačene rangove (ista aproksimacija iz koje SciPy računa p)
_, t = np.unique(np.r_[a, b], return_counts=True); nn = n1 + n2
z = (u.statistic - n1 * n2 / 2) / np.sqrt(n1 * n2 / 12 * ((nn + 1) - (t ** 3 - t).sum() / (nn * (nn - 1))))
out['strucno_skupine'] = dict(n_slaze=n1, M_slaze=a.mean(), n_ostali=n2, M_ostali=b.mean(),
                              U=u.statistic, z=z, p=u.pvalue, r=abs(z) / np.sqrt(n1 + n2))

json.dump(out, open(RES / 'dodatne_analize.json', 'w'), ensure_ascii=False, indent=1, default=float)
print('05 gotovo: results/dodatne_analize.json')
