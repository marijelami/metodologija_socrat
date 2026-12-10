"""
06 – Grafovi (Slike 1–9 u radu).

Izlaz: figures/slika1.png … figures/slika9.png
"""
import json, matplotlib, matplotlib.ticker
matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd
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
R = json.load(open(RES / 'rezultati.json'))

A = json.load(open(RES / 'napredno.json'))
BLUE, ORANGE, GRAY = '#7A4A2A', '#E08A3C', '#D2B48C'
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Liberation Sans', 'DejaVu Sans'], 'svg.fonttype': 'none', 'font.size': 10, 'axes.edgecolor': '#444444',
                     'axes.labelcolor': '#222222', 'xtick.color': '#222222', 'ytick.color': '#222222'})
hr = lambda x, d=1: f'{Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP):f}'.replace('.', ',')
N = len(D)
OUT = str(FIG) + '/'

def style(ax, grid_axis='y'):
    ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
    (ax.yaxis if grid_axis == 'y' else ax.xaxis).grid(True, color='#e5e5e5', lw=0.8); ax.set_axisbelow(True)

def ci_mean(x):
    x = np.asarray(x, float); m = x.mean(); h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return m, h

def label_bars(ax, bars, vals, fmt, dy):
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + dy, fmt(v), ha='center', va='bottom', fontsize=9)

# 1. Postotak tocnih procjena po objasnjenju
it = R['items']
names = ['DNS', 'Iznimke\n(Java)', 'Quicksort', 'Dijkstrin\nalgoritam', 'Deadlock', 'SQL JOIN']
vals = [d['tocnih'] for d in it]; cols = [BLUE if d['tocno'] else ORANGE for d in it]
fig, ax = plt.subplots(figsize=(7.5, 4), dpi=200)
bars = ax.bar(range(6), vals, color=cols, width=0.65)
label_bars(ax, bars, vals, lambda v: f'{hr(v)} %', 1.5)
ax.set_xticks(range(6)); ax.set_xticklabels(names); ax.set_ylim(0, 100); ax.set_ylabel('Točnih procjena (%)')
ax.legend([plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)], ['Točno objašnjenje', 'Objašnjenje s pogreškom'], frameon=False, loc='upper left')
style(ax); fig.tight_layout(); fig.savefig(OUT + 'slika1.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)

# 2. Histogrami ukupnog rezultata i otkrivenih pogresaka
fig, axs = plt.subplots(1, 2, figsize=(8, 3.4), dpi=200, gridspec_kw={'width_ratios': [7, 5]})
for ax, col, k, t in [(axs[0], 'ukupno', 7, 'Ukupno točnih procjena (0–6)'), (axs[1], 'otkrivene', 5, 'Otkrivene pogreške (0–4)')]:
    cnt = [int((D[col] == v).sum()) for v in range(k)]
    bars = ax.bar(range(k), cnt, color=BLUE, width=0.8, edgecolor='white')
    label_bars(ax, bars, cnt, str, 0.2)
    ax.set_xticks(range(k)); ax.set_xlabel(t); ax.set_ylim(0, max(cnt) + 2)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); style(ax)
axs[0].set_ylabel('Broj sudionika')
fig.tight_layout(); fig.savefig(OUT + 'slika2.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)

# 3. Otkrivene pogreske vs prepoznata tocna vs lazne uzbune (postotak, 95 % CI)
series = [('Otkrivene\npogreške', D.otkrivene / 4 * 100, ORANGE), ('Prepoznata točna\nobjašnjenja', D.tocna_prep / 2 * 100, BLUE),
          ('Točna objašnjenja\nproglašena pogrešnima', D.fa_n / 2 * 100, GRAY)]
fig, ax = plt.subplots(figsize=(6.2, 4), dpi=200)
ms, hs = zip(*[ci_mean(s) for _, s, _ in series])
bars = ax.bar(range(3), ms, yerr=hs, color=[c for *_, c in series], width=0.6, capsize=6, error_kw={'lw': 1.2, 'ecolor': '#3B2416'})
for b, m, h in zip(bars, ms, hs):
    ax.text(b.get_x() + b.get_width() / 2, m + h + 2, f'{hr(m)} %', ha='center', fontsize=9)
ax.set_xticks(range(3)); ax.set_xticklabels([n for n, *_ in series]); ax.set_ylim(0, 100); ax.set_ylabel('Prosječni postotak (%)')
style(ax); fig.tight_layout(); fig.savefig(OUT + 'slika3.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)

# 4. Sigurnost prema ishodu procjene (aritmeticke sredine svih procjena, 95 % CI)
L = pd.read_csv(RES / 'long.csv')
cats = [('tocno', 'Točna procjena'), ('netocno', 'Netočna procjena'), ('ne_mogu', '„Ne mogu procijeniti”')]
fig, ax = plt.subplots(figsize=(6.2, 4), dpi=200)
ms, hs = zip(*[ci_mean(L.loc[L.kat == c, 'sig']) for c, _ in cats])
bars = ax.bar(range(3), ms, yerr=hs, color=[BLUE, ORANGE, GRAY], width=0.6, capsize=6, error_kw={'lw': 1.2, 'ecolor': '#3B2416'})
for b_, v, h, (c, _) in zip(bars, ms, hs, cats):
    ax.text(b_.get_x() + b_.get_width() / 2, v + h + 0.08, hr(v, 2), ha='center', fontsize=9)
ax.set_xticks(range(3)); ax.set_xticklabels([f'{l}\nn = {int((L.kat == c).sum())}' for c, l in cats]); ax.set_ylim(1, 5); ax.set_yticks([1, 2, 3, 4, 5])
ax.set_ylabel('Sigurnost u procjenu (1–5)'); style(ax)
fig.tight_layout(); fig.savefig(OUT + 'slika4.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)

# 5. Uvjerljivost po objasnjenju (M, 95 % CI)
fig, ax = plt.subplots(figsize=(7.5, 4), dpi=200)
ms, hs = zip(*[ci_mean(D[f'o{i}_uvjerljivost']) for i in range(1, 7)])
bars = ax.bar(range(6), ms, yerr=hs, color=cols, width=0.65, capsize=5, error_kw={'lw': 1.2, 'ecolor': '#3B2416'})
for b, v, h in zip(bars, ms, hs):
    ax.text(b.get_x() + b.get_width() / 2, v + h + 0.06, hr(v, 2), ha='center', fontsize=9)
ax.set_xticks(range(6)); ax.set_xticklabels(names); ax.set_ylim(1, 5); ax.set_yticks([1, 2, 3, 4, 5]); ax.set_ylabel('Uvjerljivost (1–5)')
ax.legend([plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)], ['Točno objašnjenje', 'Objašnjenje s pogreškom'], frameon=False, loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=2)
style(ax); fig.tight_layout(); fig.savefig(OUT + 'slika5.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)

# 6. Toplinska karta Spearmanovih korelacija
from matplotlib.colors import LinearSegmentedColormap
HV = [('znanje_inf', 'Samoprocjena znanja'), ('ai_ucestalost', 'Korištenje AI alata'), ('provjera_ucestalost', 'Učestalost provjere'),
      ('M_pozn', 'Poznatost pojmova'), ('M_sig', 'Sigurnost'), ('M_uvj', 'Uvjerljivost'), ('stav_strucno_tocno', '„Stručno = točno”'),
      ('stav_prepoznajem', '„Mogu prepoznati pogrešku”'), ('ukupno', 'Ukupno točnih'), ('otkrivene', 'Otkrivene pogreške'), ('ne_mogu', '„Ne mogu procijeniti”')]
k = len(HV); M = np.full((k, k), np.nan); P = np.full((k, k), np.nan)
for i in range(k):
    for j in range(i):
        r_, p_ = stats.spearmanr(D[HV[i][0]], D[HV[j][0]]); M[i, j] = r_; P[i, j] = p_
cmap = LinearSegmentedColormap.from_list('smedje_narancasto', ['#4A2A14', '#9C6B43', '#E8D8C3', '#F7F1E8', '#F6C9A0', '#E8853A', '#A84A12'])
fig, ax = plt.subplots(figsize=(6.6, 5.6), dpi=200)
im = ax.imshow(np.ma.masked_invalid(M), cmap=cmap, vmin=-1, vmax=1)
for i in range(k):
    for j in range(i):
        v = M[i, j]; star = '*' if P[i, j] < 0.05 else ''
        ax.text(j, i, ('0,00' if abs(v) < 0.005 else hr(v, 2).replace('-', '−')) + star, ha='center', va='center', fontsize=7.8,
                color='white' if abs(v) >= 0.55 else '#2B1A0E', fontweight='bold' if star else 'normal')
ax.set_xticks(range(k - 1)); ax.set_xticklabels([l for _, l in HV[:-1]], rotation=45, ha='right', fontsize=9)
ax.set_yticks(range(1, k)); ax.set_yticklabels([l for _, l in HV[1:]], fontsize=9)
ax.set_xlim(-0.5, k - 1.5); ax.set_ylim(k - 0.5, 0.5)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02); cb.set_label('Spearmanov ρ')
cb.set_ticks([-1, -0.5, 0, 0.5, 1]); cb.set_ticklabels(['−1', '−0,5', '0', '0,5', '1']); cb.outline.set_visible(False)
fig.tight_layout(); fig.savefig(OUT + 'slika6.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)

# 7. Otkrivene pogreske prema uvjerenju "strucno = tocno"
g = D.stav_strucno_tocno >= 4
grp = [('Ne slaže se ili neodlučan/a\n(1–3)', D.loc[~g, 'otkrivene']), ('Slaže se\n(4–5)', D.loc[g, 'otkrivene'])]
fig, ax = plt.subplots(figsize=(5.4, 4), dpi=200)
ms, hs = zip(*[ci_mean(x) for _, x in grp])
bars = ax.bar(range(2), ms, yerr=hs, color=[BLUE, ORANGE], width=0.55, capsize=6, error_kw={'lw': 1.2, 'ecolor': '#3B2416'})
for b_, v, h, (_, x) in zip(bars, ms, hs, grp):
    ax.text(b_.get_x() + b_.get_width() / 2, v + h + 0.08, hr(v, 2), ha='center', fontsize=9)
ax.set_xticks(range(2)); ax.set_xticklabels([f'{l}\nn = {len(x)}' for l, x in grp]); ax.set_ylim(0, 4); ax.set_yticks([0, 1, 2, 3, 4]); ax.set_ylabel('Otkrivene pogreške (0–4)')
ax.set_xlabel('„Objašnjenja koja zvuče stručno obično su i točna.”'); style(ax)
fig.tight_layout(); fig.savefig(OUT + 'slika7.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)

# 8. Postupanje - ukupno za sva objasnjenja
lab = ['Prihvatio/la bih\nbez provjere', 'Drugi AI alat\nili internet', 'Udžbenik ili\ndokumentacija', 'Nastavnik\nili kolega', 'Ne bih ga\nkoristio/la']
allp = pd.concat([D[f'o{i}_postupak'] for i in range(1, 7)])
p = [100 * (allp == k).mean() for k in range(1, 6)]
fig, ax = plt.subplots(figsize=(7.5, 4), dpi=200)
bars = ax.bar(range(5), p, color=[ORANGE, BLUE, BLUE, BLUE, GRAY], width=0.65)
label_bars(ax, bars, p, lambda v: f'{hr(v)} %', 0.8)
ax.set_xticks(range(5)); ax.set_xticklabels(lab, fontsize=9); ax.set_ylabel('Postotak svih odgovora (%)'); ax.set_ylim(0, max(p) + 8)
style(ax); fig.tight_layout(); fig.savefig(OUT + 'slika8.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)

# 9. Stavovi - postotak slaganja
st = sorted(R['stavovi'], key=lambda s: s[6])
short = {'Općenito vjerujem objašnjenjima koja daje umjetna inteligencija.': 'Općenito vjerujem AI objašnjenjima',
         'Objašnjenja AI alata koja zvuče stručno obično su i točna.': 'Ono što zvuči stručno obično je točno',
         'Provjeravam informacije koje dobijem od AI alata.': 'Provjeravam informacije od AI alata',
         'Smatram da mogu prepoznati kada AI alat daje pogrešno objašnjenje iz informatike.': 'Mogu prepoznati pogrešno AI objašnjenje',
         'Zabrinut/a sam da bih mogao/la usvojiti pogrešno znanje korištenjem AI alata.': 'Zabrinut/a sam zbog pogrešnog znanja',
         'AI alati olakšavaju razumijevanje nastavnog gradiva.': 'AI olakšava razumijevanje gradiva',
         'Nastavnici bi trebali upozoravati studente na moguće pogreške AI alata.': 'Nastavnici bi trebali upozoravati na pogreške',
         'Fakulteti bi trebali poučavati studente kako kritički procjenjivati objašnjenja AI alata.': 'Fakulteti bi trebali poučavati kritičku procjenu'}
fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=200)
bars = ax.barh(range(8), [s[6] for s in st], color=BLUE, height=0.6)
for b_, s in zip(bars, st):
    ax.text(b_.get_width() + 1, b_.get_y() + b_.get_height() / 2, f'{hr(s[6])} %', va='center', fontsize=9)
ax.set_yticks(range(8)); ax.set_yticklabels([short[s[0]] for s in st]); ax.set_xlim(0, 100)
ax.set_xlabel('Slaže se ili se potpuno slaže (%)'); style(ax, 'x')
fig.tight_layout(); fig.savefig(OUT + 'slika9.png', facecolor='white', bbox_inches='tight', pad_inches=0.12); plt.close(fig)
print('ok')
