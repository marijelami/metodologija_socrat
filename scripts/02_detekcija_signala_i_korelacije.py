"""
02 – Teorija detekcije signala, metakognitivna rezolucija, pouzdanost i korelacije.

Izračunava d′ i c (log-linearna korekcija), Goodman-Kruskalovu gamu, indeks
pretjerane sigurnosti, Cronbachov α s bootstrap intervalima, Wilsonove
intervale, Spearmanove korelacije s bootstrap intervalima te Holmovu i
Benjamini-Hochbergovu korekciju; priprema podatke u dugom formatu za R.
Izlaz: results/long.csv, results/izvedeno2.csv, results/napredno.json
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

df = pd.read_csv(RES / 'izvedeno.csv')
N = len(df)
ITEMS = [1, 2, 3, 4, 5, 6]
ERR = [1, 3, 4, 5]; OK = [2, 6]
rng = np.random.default_rng(2026)
A = {}

# ---------- long format ----------
rows = []
for _, r in df.iterrows():
    for i in ITEMS:
        rows.append(dict(id=int(r.ID), item=i, err=int(i in ERR), procjena=int(r[f'o{i}_procjena']), tocno=int(r[f't{i}']),
                         pozn=r[f'o{i}_poznatost'], sig=r[f'o{i}_sigurnost'], uvj=r[f'o{i}_uvjerljivost'], post=int(r[f'o{i}_postupak']),
                         znanje=r.znanje_inf, ai=r.ai_ucestalost, ai_svak=int(r.ai_ucestalost == 4), strucno=r.stav_strucno_tocno,
                         povjerenje=r.stav_povjerenje, prepoznajem=r.stav_prepoznajem, godina=r.godina, spol=r.spol))
L = pd.DataFrame(rows)
L['ne_mogu'] = (L.procjena == 4).astype(int)
L['ocj_tocnim'] = (L.procjena == 1).astype(int)
L['bez_prov'] = (L.post == 1).astype(int)
L['flag'] = L.procjena.isin([2, 3]).astype(int)
L['kat'] = np.where(L.ne_mogu == 1, 'ne_mogu', np.where(L.tocno == 1, 'tocno', 'netocno'))
L.to_csv(RES / 'long.csv', index=False)

# ---------- screening ----------
stav = [c for c in df.columns if c.startswith('stav_')]
A['straight_stav'] = int((df[stav].nunique(axis=1) == 1).sum())
A['straight_proc'] = int((df[[f'o{i}_procjena' for i in ITEMS]].nunique(axis=1) == 1).sum())
A['straight_uvj'] = int((df[[f'o{i}_uvjerljivost' for i in ITEMS]].nunique(axis=1) == 1).sum())
A['straight_sig'] = int((df[[f'o{i}_sigurnost' for i in ITEMS]].nunique(axis=1) == 1).sum())
A['missing'] = int(df[[c for c in df.columns if c.startswith('o') or c.startswith('stav')]].isna().sum().sum())

# ---------- reliability ----------
def alpha(X):
    X = np.asarray(X, float); k = X.shape[1]
    return k / (k - 1) * (1 - X.var(axis=0, ddof=1).sum() / X.sum(axis=1).var(ddof=1))
def alpha_ci(X, B=5000):
    X = np.asarray(X, float); n = len(X)
    bs = [alpha(X[rng.integers(0, n, n)]) for _ in range(B)]
    return np.percentile(bs, [2.5, 97.5])
rel = {}
for k, cols in [('pozn', [f'o{i}_poznatost' for i in ITEMS]), ('sig', [f'o{i}_sigurnost' for i in ITEMS]),
                ('uvj', [f'o{i}_uvjerljivost' for i in ITEMS]), ('tocno6', [f't{i}' for i in ITEMS]), ('otkr4', [f't{i}' for i in ERR])]:
    a = alpha(df[cols]); lo, hi = alpha_ci(df[cols])
    tot = df[cols].sum(axis=1)
    citc = [stats.pearsonr(df[c], tot - df[c])[0] for c in cols]
    rel[k] = dict(alpha=round(a, 2), lo=round(lo, 2), hi=round(hi, 2), citc_min=round(min(citc), 2), citc_max=round(max(citc), 2))
A['rel'] = rel
# item discrimination for accuracy items (corrected item-total, point-biserial)
tot6 = df[[f't{i}' for i in ITEMS]].sum(axis=1)
A['item_disc'] = {i: round(stats.pearsonr(df[f't{i}'], tot6 - df[f't{i}'])[0], 2) for i in ITEMS}

# ---------- Wilson CI for item accuracy ----------
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (c - h), 1), round(100 * (c + h), 1)
A['wilson'] = {i: wilson(int(df[f't{i}'].sum()), N) for i in ITEMS}
A['wilson_p1'] = {i: wilson(int((df[f'o{i}_procjena'] == 1).sum()), N) for i in ITEMS}

# ---------- Signal detection ----------
# signal = explanation contains an error; "yes" = rated as containing error / incorrect (procjena 2 or 3)
H = (df.otkrivene + 0.5) / (4 + 1)
fa_n = sum(df[f'o{i}_procjena'].isin([2, 3]).astype(int) for i in OK)
FA = (fa_n + 0.5) / (2 + 1)
dprime = stats.norm.ppf(H) - stats.norm.ppf(FA)
crit = -(stats.norm.ppf(H) + stats.norm.ppf(FA)) / 2
df['dprime'] = dprime; df['c'] = crit; df['fa_n'] = fa_n
def one_sample(x):
    w = stats.wilcoxon(x, method='approx'); z = float(w.zstatistic)
    return dict(M=round(x.mean(), 2), SD=round(x.std(), 2), Md=round(float(np.median(x)), 2), W=float(w.statistic), z=round(z, 2), p=float(w.pvalue), r=round(abs(z) / np.sqrt(len(x)), 2),
                ci=[round(v, 2) for v in np.percentile([rng.choice(x, len(x)).mean() for _ in range(5000)], [2.5, 97.5])])
A['sdt'] = dict(hit=round(100 * df.otkrivene.sum() / (4 * N), 1), fa=round(100 * fa_n.sum() / (2 * N), 1),
                d=one_sample(df.dprime.values), c=one_sample(df.c.values),
                d_pos=int((df.dprime > 0).sum()), d_le0=int((df.dprime <= 0).sum()), c_pos=int((df.c > 0).sum()))
# group-level dprime from pooled rates
Hg = df.otkrivene.sum() / (4 * N); FAg = fa_n.sum() / (2 * N)
A['sdt']['d_group'] = round(stats.norm.ppf(Hg) - stats.norm.ppf(FAg), 2)
A['sdt']['c_group'] = round(-(stats.norm.ppf(Hg) + stats.norm.ppf(FAg)) / 2, 2)
# sensitivity: treat "ne mogu" trials as missing
d2, c2 = [], []
for _, r in df.iterrows():
    e = [r[f'o{i}_procjena'] for i in ERR if r[f'o{i}_procjena'] != 4]
    o = [r[f'o{i}_procjena'] for i in OK if r[f'o{i}_procjena'] != 4]
    if len(e) == 0 or len(o) == 0:
        continue
    h = (sum(x in (2, 3) for x in e) + 0.5) / (len(e) + 1); fa = (sum(x in (2, 3) for x in o) + 0.5) / (len(o) + 1)
    d2.append(stats.norm.ppf(h) - stats.norm.ppf(fa)); c2.append(-(stats.norm.ppf(h) + stats.norm.ppf(fa)) / 2)
A['sdt_sens'] = dict(n=len(d2), d=one_sample(np.array(d2)), c=one_sample(np.array(c2)))
# correlates of d' and c
sdt_corr = []
for col, lab in [('znanje_inf', 'Samoprocjena znanja iz informatike'), ('M_pozn', 'Prosječna poznatost pojmova'), ('ai_ucestalost', 'Učestalost korištenja AI alata'),
                 ('stav_povjerenje', 'Opće povjerenje u AI objašnjenja'), ('stav_strucno_tocno', '„Stručno zvuči = točno”'), ('stav_prepoznajem', '„Mogu prepoznati pogrešku”')]:
    a = stats.spearmanr(df[col], df.dprime); b = stats.spearmanr(df[col], df.c)
    sdt_corr.append([lab, [round(a[0], 2), float(a[1])], [round(b[0], 2), float(b[1])]])
A['sdt_corr'] = sdt_corr

# ---------- Metacognitive calibration: Goodman-Kruskal gamma ----------
def gk_gamma(x, y):
    c = d = 0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            s = (x[i] - x[j]) * (y[i] - y[j])
            if s > 0: c += 1
            elif s < 0: d += 1
    return np.nan if c + d == 0 else (c - d) / (c + d)
g_all, g_ex = [], []
for _, r in df.iterrows():
    s = [r[f'o{i}_sigurnost'] for i in ITEMS]; t = [r[f't{i}'] for i in ITEMS]
    g_all.append(gk_gamma(s, t))
    keep = [i for i in ITEMS if r[f'o{i}_procjena'] != 4]
    g_ex.append(gk_gamma([r[f'o{i}_sigurnost'] for i in keep], [r[f't{i}'] for i in keep]))
g_all = np.array(g_all); g_ex = np.array(g_ex)
A['gamma_all'] = dict(n=int((~np.isnan(g_all)).sum()), **one_sample(g_all[~np.isnan(g_all)]))
A['gamma_ex'] = dict(n=int((~np.isnan(g_ex)).sum()), **one_sample(g_ex[~np.isnan(g_ex)]))
# overconfidence index (excluding "ne mogu"): mean confidence rescaled 0-1 minus proportion correct
oc = []
for _, r in df.iterrows():
    keep = [i for i in ITEMS if r[f'o{i}_procjena'] != 4]
    if keep:
        conf = np.mean([(r[f'o{i}_sigurnost'] - 1) / 4 for i in keep]); acc = np.mean([r[f't{i}'] for i in keep])
        oc.append(conf - acc)
A['overconf'] = dict(n=len(oc), **one_sample(np.array(oc)))

# ---------- Bootstrap CI + Holm/BH for person-level Spearman ----------
preds = [('znanje_inf', 'Samoprocjena znanja iz informatike'), ('M_pozn', 'Prosječna poznatost pojmova'),
         ('M_uvj', 'Prosječna uvjerljivost objašnjenja'),
         ('ai_ucestalost', 'Učestalost korištenja AI alata'), ('provjera_ucestalost', 'Učestalost provjere informacija'),
         ('stav_povjerenje', 'Opće povjerenje u AI objašnjenja'), ('stav_strucno_tocno', '„Stručno zvuči = točno”'),
         ('stav_prepoznajem', '„Mogu prepoznati pogrešku”')]
outs = [('ukupno', 'Ukupno točnih'), ('otkrivene', 'Otkrivene pogreške'), ('dprime', "Osjetljivost d′")]
def boot_rho(x, y, B=5000):
    x = np.asarray(x); y = np.asarray(y); n = len(x); out = []
    for _ in range(B):
        ix = rng.integers(0, n, n); xs, ys = x[ix], y[ix]
        if xs.std() == 0 or ys.std() == 0: continue
        out.append(stats.spearmanr(xs, ys)[0])
    return np.percentile(out, [2.5, 97.5])
cells = []
for c, l in preds:
    for o, _ in outs:
        rho, p = stats.spearmanr(df[c], df[o]); lo, hi = boot_rho(df[c], df[o])
        cells.append(dict(pred=l, out=o, rho=round(rho, 2), p=float(p), lo=round(lo, 2), hi=round(hi, 2)))
ps = np.array([c['p'] for c in cells]); m = len(ps)
order = np.argsort(ps); holm = np.empty(m); run = 0
for k, ix in enumerate(order):
    run = max(run, min(1, (m - k) * ps[ix])); holm[ix] = run
bh = np.empty(m); prev = 1
for k in range(m - 1, -1, -1):
    ix = order[k]; prev = min(prev, ps[ix] * m / (k + 1)); bh[ix] = prev
for c, h, b in zip(cells, holm, bh):
    c['holm'] = float(h); c['bh'] = float(b)
A['corr_boot'] = cells; A['corr_m'] = m

# ---------- sensitivity power ----------
za, zb = stats.norm.ppf(0.975), stats.norm.ppf(0.80)
A['power_r'] = round(float(np.tanh((za + zb) / np.sqrt(N - 3))), 2)
A['power_dz'] = round(float((za + zb) / np.sqrt(N) / np.sqrt(3 / np.pi)), 2)  # Wilcoxon ARE 3/pi
n1, n2 = int((df.ai_ucestalost == 4).sum()), int((df.ai_ucestalost < 4).sum()); A['n_ai'] = [n1, n2]
A['power_d_mw'] = round(float((za + zb) * np.sqrt(1 / n1 + 1 / n2) / np.sqrt(3 / np.pi)), 2)

df.to_csv(RES / 'izvedeno2.csv', index=False)
json.dump(A, open(RES / 'napredno.json', 'w'), ensure_ascii=False, indent=1, default=float)
print('02 gotovo: results/long.csv, results/izvedeno2.csv, results/napredno.json')
