"""
06 – Grafovi (Slike 1–9 u radu).

Izlaz: figures/slika1.png … figures/slika9.png (i ista slika u SVG formatu za umetanje u Word)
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

def save(fig, name):
    for ext in ('png', 'svg'):
        fig.savefig(OUT + f'{name}.{ext}', facecolor='white', bbox_inches='tight', pad_inches=0.12)
    plt.close(fig)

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
style(ax); fig.tight_layout(); save(fig, 'slika1')

# 2. Histogrami ukupnog rezultata i otkrivenih pogresaka
fig, axs = plt.subplots(1, 2, figsize=(8, 3.4), dpi=200, gridspec_kw={'width_ratios': [7, 5]})
for ax, col, k, t in [(axs[0], 'ukupno', 7, 'Ukupno točnih procjena (0–6)'), (axs[1], 'otkrivene', 5, 'Otkrivene pogreške (0–4)')]:
    cnt = [int((D[col] == v).sum()) for v in range(k)]
    bars = ax.bar(range(k), cnt, color=BLUE, width=0.8, edgecolor='white')
    label_bars(ax, bars, cnt, str, 0.2)
    ax.set_xticks(range(k)); ax.set_xlabel(t); ax.set_ylim(0, max(cnt) + 2)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); style(ax)
axs[0].set_ylabel('Broj sudionika')
fig.tight_layout(); save(fig, 'slika2')

# 3. Otkrivene pogreske vs prepoznata tocna vs lazne uzbune (postotak, 95 % CI)
series = [('Otkrivene\npogreške', D.otkrivene / 4 * 100, ORANGE), ('Prepoznata točna\nobjašnjenja', D.tocna_prep / 2 * 100, BLUE),
          ('Točna objašnjenja\nproglašena pogrešnima', D.fa_n / 2 * 100, GRAY)]
fig, ax = plt.subplots(figsize=(6.2, 4), dpi=200)
ms, hs = zip(*[ci_mean(s) for _, s, _ in series])
bars = ax.bar(range(3), ms, yerr=hs, color=[c for *_, c in series], width=0.6, capsize=6, error_kw={'lw': 1.2, 'ecolor': '#3B2416'})
for b, m, h in zip(bars, ms, hs):
    ax.text(b.get_x() + b.get_width() / 2, m + h + 3, f'{hr(m)} %', ha='center', fontsize=9)
ax.set_xticks(range(3)); ax.set_xticklabels([n for n, *_ in series]); ax.set_ylim(0, 110); ax.set_yticks(range(0, 101, 20)); ax.set_ylabel('Prosječni postotak (%)')
style(ax); fig.tight_layout(); save(fig, 'slika3')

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
fig.tight_layout(); save(fig, 'slika4')

# 5. Uvjerljivost po objasnjenju (M, 95 % CI)
fig, ax = plt.subplots(figsize=(7.5, 4), dpi=200)
ms, hs = zip(*[ci_mean(D[f'o{i}_uvjerljivost']) for i in range(1, 7)])
bars = ax.bar(range(6), ms, yerr=hs, color=cols, width=0.65, capsize=5, error_kw={'lw': 1.2, 'ecolor': '#3B2416'})
for b, v, h in zip(bars, ms, hs):
    ax.text(b.get_x() + b.get_width() / 2, v + h + 0.06, hr(v, 2), ha='center', fontsize=9)
ax.set_xticks(range(6)); ax.set_xticklabels(names); ax.set_ylim(1, 5); ax.set_yticks([1, 2, 3, 4, 5]); ax.set_ylabel('Uvjerljivost (1–5)')
ax.legend([plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)], ['Točno objašnjenje', 'Objašnjenje s pogreškom'], frameon=False, loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=2)
style(ax); fig.tight_layout(); save(fig, 'slika5')

# 6. Spearmanove korelacije s brojem otkrivenih pogresaka (vodoravni stupci)
HV = [('znanje_inf', 'Samoprocjena znanja'), ('ai_ucestalost', 'Korištenje AI alata'), ('provjera_ucestalost', 'Učestalost provjere'),
      ('M_pozn', 'Poznatost pojmova'), ('M_sig', 'Sigurnost u procjenu'), ('M_uvj', 'Uvjerljivost objašnjenja'),
      ('stav_strucno_tocno', '„Stručno zvuči = točno”'), ('stav_prepoznajem', '„Mogu prepoznati pogrešku”'), ('ne_mogu', 'Odgovori „Ne mogu procijeniti”')]
res = sorted([(l, *stats.spearmanr(D[c], D['otkrivene'])) for c, l in HV], key=lambda t: t[1])
labs, rs, ps = zip(*res)
cols = [(ORANGE if r_ > 0 else BLUE) if p_ < .05 else ('#F3C9A2' if r_ > 0 else '#CDB49C') for r_, p_ in zip(rs, ps)]
fig, ax = plt.subplots(figsize=(5.4, 3.6), dpi=200)
y = np.arange(len(rs))
ax.barh(y, rs, color=cols, height=0.62, edgecolor=['none' if p_ < .05 else '#8C7A6B' for p_ in ps], linewidth=0.6)
ax.axvline(0, color='#444444', lw=0.9)
for yi, r_, p_ in zip(y, rs, ps):
    ax.text(r_ + (0.03 if r_ >= 0 else -0.03), yi, hr(r_, 2).replace('-', '−') + ('*' if p_ < .05 else ''), va='center',
            ha='left' if r_ >= 0 else 'right', fontsize=9, fontweight='bold' if p_ < .05 else 'normal')
ax.set_yticks(y); ax.set_yticklabels(labs, fontsize=9)
ax.set_xlim(-1, 1); ax.set_xticks([-1, -0.5, 0, 0.5, 1]); ax.set_xticklabels(['−1', '−0,5', '0', '0,5', '1'])
ax.set_xlabel('Spearmanov ρ s brojem otkrivenih pogrešaka')
ax.spines['left'].set_visible(False); ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False); ax.tick_params(axis='y', length=0)
ax.xaxis.grid(True, color='#e5e5e5', lw=0.8); ax.set_axisbelow(True)
save(fig, 'slika6')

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
fig.tight_layout(); save(fig, 'slika7')

# 8. Postupanje - ukupno za sva objasnjenja (prstenasti grafikon)
lab = ['Prihvatio/la bih\nbez provjere', 'Drugi AI alat\nili internet', 'Udžbenik ili\ndokumentacija', 'Nastavnik\nili kolega', 'Ne bih ga\nkoristio/la']
allp = pd.concat([D[f'o{i}_postupak'] for i in range(1, 7)])
cnt = [int((allp == k).sum()) for k in range(1, 6)]; pct = [100 * c / len(allp) for c in cnt]
colors = [ORANGE, '#9C6B43', '#5C3A21', '#C9A07A', '#D9CBBB']
keep = [k for k in range(5) if cnt[k] > 0]
fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=200)
wedges, _ = ax.pie([cnt[k] for k in keep], colors=[colors[k] for k in keep], startangle=90, counterclock=False,
                   wedgeprops=dict(width=0.38, edgecolor='white', linewidth=2))
ax.text(0, 0.07, str(len(allp)), ha='center', va='center', fontsize=16, fontweight='bold', color='#2B1D14')
ax.text(0, -0.17, 'odgovora', ha='center', va='center', fontsize=9, color='#4A3A2E')
# položaj natpisa: razmakni natpise na istoj strani da se ne preklapaju
pos = []
for w, k in zip(wedges, keep):
    ang = np.deg2rad((w.theta2 + w.theta1) / 2); pos.append([k, np.cos(ang), np.sin(ang), 1.15 * np.sin(ang)])
for side in (1, -1):
    grp = sorted([q for q in pos if np.sign(q[1]) == side or (q[1] == 0 and side == 1)], key=lambda q: -q[3])
    for a_, b_ in zip(grp, grp[1:]):
        if a_[3] - b_[3] < 0.42: b_[3] = a_[3] - 0.42
for k, xx, yy, ty in pos:
    ax.annotate(f'{lab[k]}\n{hr(pct[k])} %', xy=(0.99 * xx, 0.99 * yy), xytext=(1.32 * np.sign(xx), ty), ha='left' if xx >= 0 else 'right',
                va='center', fontsize=9, color='#2B1D14', linespacing=1.15,
                arrowprops=dict(arrowstyle='-', color='#8C7A6B', lw=0.8, connectionstyle='angle,angleA=0,angleB=90', shrinkA=2, shrinkB=0))
ax.set_aspect('equal'); ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.3, 1.3)
save(fig, 'slika8')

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
fig.tight_layout(); save(fig, 'slika9')
print('ok')
