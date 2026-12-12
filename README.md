# Istraživanje pedagoških rizika korištenja umjetne inteligencije u IKT obrazovanju

Podaci i kod za statističku analizu u radu **„Istraživanje pedagoških rizika korištenja umjetne inteligencije u IKT obrazovanju”** (Marijela Miličević, seminarski rad iz kolegija Metodologija istraživanja u odgoju i obrazovanju, 2026).

Istraživanje je pilot-studija koja se nastavlja na benchmark **SocraticTrap-CS**:

> Miličević, M., Rovis, M., Karlović, R., Baressi Šegota, S., Mrzljak, V., Lorencin, I. i Etinger, D. (2026). The Socratic trap: Benchmarking the capacity of large language models to generate strategic misconceptions in computer science education. *Information, 17*(7), 706. https://doi.org/10.3390/info17070706

U benchmarku su uvjerljivost strateških zabluda procjenjivali stručnjaci, a ova pilot-studija ispituje mogu li pogreške u AI objašnjenjima prepoznati sami studenti. Svih šest objašnjenja preuzeto je iz skupa podataka benchmarka ([FIPU-SPIN/socratic_trap](https://github.com/FIPU-SPIN/socratic_trap)) i prevedeno na hrvatski: NET_03 (DNS; Qwen3 235B, strateška zabluda), PLP_05 (iznimke u Javi; Gemma 4 31B, točno), ALG_01 (Quicksort; Qwen3 235B, strateška zabluda), ALG_02 (Dijkstrin algoritam; Gemma 4 31B, očita halucinacija), OS_04 (deadlock; Llama 4 Scout, strateška zabluda) i DB_03 (SQL JOIN; DeepSeek-R1 70B, točno). Četiri objašnjenja sadrže pogrešku (tri strateške zablude i jednu očitu halucinaciju), a dva su točna. Studenti (N = 13) procijenili su svih šest objašnjenja (ukupno 78 procjena). Anketa je bila otvorena od 3. studenog do 8. prosinca 2026. Analiza obuhvaća:

- kodiranje odgovora iz izvornog izvoza Google Formsa;

- deskriptivnu statistiku;
- Wilcoxonov test ekvivalentnih parova i Mann-Whitneyjev U-test;
- Spearmanove korelacije;
- grafove (Slike 1–9 u radu, PNG i SVG).

Z-vrijednosti Mann-Whitneyjeva testa računaju se uz korekciju za izjednačene rangove, a sve vrijednosti zaokružuju se „pola prema gore” (npr. 81,25 → 81,3), kao u radu.

## Struktura repozitorija

```
.
├── instrument/
│   ├── upitnik_pilot.md            # sadržaj ankete korištene u pilotu (Google Forms)
│   └── generator_ankete_google_forms.gs  # Apps Script generator ankete (verzije A/B)
├── data/
│   ├── raw/odgovori_google_forms.xlsx  # izvorni (anonimizirani) izvoz odgovora iz Google Formsa
│   └── Kodirani_odgovori.xlsx      # kodirani odgovori, ključ točnosti i šifrarnik (izrađuje 00)
├── scripts/
│   ├── 00_kodiranje_odgovora.py
│   ├── 01_priprema_i_osnovne_analize.py
│   ├── 02_detekcija_signala_i_korelacije.py
│   ├── 04_deskriptivna_statistika.py
│   ├── 05_dodatne_analize.py
│   └── 06_grafovi.py
├── results/                        # izračunati rezultati (JSON, CSV)
├── figures/                        # grafovi (Slike 1–9)
├── requirements.txt                # Python paketi
└── run_all.sh                      # pokreće cijelu analizu
```

## Instrument

Pilot je proveden anketom u Google Formsu; njezin sadržaj (pitanja, ponuđeni odgovori i šest objašnjenja redom kojim su prikazana) nalazi se u `instrument/upitnik_pilot.md`.

`instrument/generator_ankete_google_forms.gs` je Google Apps Script koji automatski izrađuje anketu u Google Formsu (dvije verzije, A i B, s obrnutim redoslijedom objašnjenja). Pokreće se tako da se na [script.google.com](https://script.google.com) otvori novi projekt, zalijepi kôd i pokrene glavna funkcija. Generator je radna verzija instrumenta: tekstovi su na engleskom, a ljestvica procjene drukčija je od one u pilotu (`sadrži očitu pogrešku` / `sadrži suptilnu pogrešku` umjesto `djelomično točno` / `netočno`). Za pilot vrijedi `upitnik_pilot.md`.

## Podaci

Datoteka `data/raw/odgovori_google_forms.xlsx` izvorni je izvoz odgovora iz Google Formsa, iz kojeg su uklonjeni odgovori na otvorena pitanja. Skripta `00_kodiranje_odgovora.py` iz nje zadržava sudionike koji su pristali sudjelovati, tekstualne odgovore pretvara u brojčane šifre i izrađuje `data/Kodirani_odgovori.xlsx`, koja sadrži tri lista:

- **Podaci**: jedan redak po sudioniku (ID 1–13, redom predaje), sa svim odgovorima i izvedenim varijablama;
- **Ključ**: koja su objašnjenja točna, a koja sadrže pogrešku;
- **Šifrarnik**: opis svih varijabli i njihovih šifri.

Podaci su anonimni i ne sadrže osobne podatke sudionika.

## Pokretanje

Potreban je **Python 3.10+**.

```bash
# 1. Paketi
pip install -r requirements.txt

# 2. Cijela analiza
bash run_all.sh
```

Skripte se mogu pokretati i pojedinačno iz korijena repozitorija, redom (00, 01, 02, 04, 05, 06), jer svaka koristi izlaze prethodnih:

```bash
python3 scripts/00_kodiranje_odgovora.py
python3 scripts/01_priprema_i_osnovne_analize.py
python3 scripts/02_detekcija_signala_i_korelacije.py
python3 scripts/04_deskriptivna_statistika.py
python3 scripts/05_dodatne_analize.py
python3 scripts/06_grafovi.py
```

Bootstrap postupci koriste fiksno sjeme (`2026`), pa ponovljeno pokretanje daje iste rezultate.

## Što koja skripta radi

| Skripta | Sadržaj | Izlaz |
|---|---|---|
| `01_priprema_i_osnovne_analize.py` | bodovanje točnosti prema ključu, izvedene varijable, frekvencije, deskriptiva po objašnjenjima, Wilcoxonovi i Mann-Whitneyjevi testovi, Spearmanove korelacije | `izvedeno.csv`, `rezultati.json` |
| `02_detekcija_signala_i_korelacije.py` | podaci u dugom formatu, stope otkrivanja i lažnih uzbuna; skripta računa i dodatne pokazatelje (npr. teorija detekcije signala, bootstrap intervali) koji nisu prikazani u radu | `long.csv`, `izvedeno2.csv`, `napredno.json` |
| `04_deskriptivna_statistika.py` | deskriptivna statistika glavnih varijabli, Shapiro-Wilkov test, korelacijska matrica, izvoz podataka | `deskriptiva.json`, `podaci_siroki_format.csv`, `podaci_dugi_format.csv` |
| `05_dodatne_analize.py` | analiza osjetljivosti bez jednoličnih odgovora, dodatne usporedbe navedene u tekstu | `dodatne_analize.json` |
| `06_grafovi.py` | Slike 1–9 | `figures/slika1.png` … `slika9.png` |

## Povezanost s radom

| U radu | Izvor |
|---|---|
| Tablica 1, 4, 5, 7, 8, 9 (uzorak, korištenje AI-ja, točnost po objašnjenjima, korelacije, stavovi) | `results/rezultati.json` |
| Tablica 3, 6 (deskriptiva, procjene po objašnjenjima) | `results/deskriptiva.json` |
| Usporedbe skupina prema uvjerenju „stručno = točno” | `results/dodatne_analize.json` |
| Slike 1–9 | `figures/` |

## Programska podrška

Analize i grafovi izrađeni su u Pythonu 3.13 (pandas, SciPy, Matplotlib).

## Licenca

Kod je objavljen pod licencom MIT (vidi `LICENSE`).
