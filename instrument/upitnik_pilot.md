# Upitnik korišten u pilotu

**Naslov ankete:** Prepoznavanje i procjena točnosti AI-generiranih objašnjenja u informatičkom obrazovanju
**Platforma:** Google Forms (11 stranica)
**Kontakt istraživačice:** marijela.milicevic@unipu.hr

Sadržaj je preuzet iz objavljenog obrasca. Šifre u zagradama odgovaraju stupcima u `data/Kodirani_odgovori.xlsx`.

## Pristanak

Potvrđujem da sam pročitao/la informacije o istraživanju, da razumijem kako je sudjelovanje dobrovoljno i anonimno te da pristajem sudjelovati.
- Pristajem sudjelovati / Ne pristajem sudjelovati

## 1. dio: Opći podaci i iskustvo korištenja AI alata

1. Spol (`spol`): Muško; Žensko; Nebinarno; Ne želim se izjasniti
2. Godina studija (`godina`): 1., 2. ili 3. godina prijediplomskog studija; 1. ili 2. godina diplomskog studija
3. Kako biste procijenili svoje opće znanje iz informatike? (`znanje_inf`): 1 (vrlo slabo) – 5
4. Koliko često koristite AI alate (npr. ChatGPT, Claude, Gemini...) za učenje? (`ai_ucestalost`): Nikad; Rijetko; Mjesečno; Tjedno; Svakodnevno
5. U koje svrhe najčešće koristite AI alate tijekom učenja? Više odgovora (`svrha_*`): objašnjenje i razumijevanje gradiva; pisanje ili ispravljanje koda; priprema za ispite; pisanje seminara i rješavanje zadataka; provjera ili dodatno objašnjavanje dobivenih odgovora
6. Koliko često provjeravate točnost informacija koje dobijete od AI alata? (`provjera_ucestalost`): Nikad; Rijetko; Ponekad; Često; Uvijek

## 2. dio: Procjena AI-generiranih objašnjenja

Uputa: U nastavku ćete pročitati šest objašnjenja informatičkih pojmova. Za svako objašnjenje odgovorite na ista pitanja. Procjenjujte samo tekst koji ste pročitali, oslanjajući se na svoje postojeće znanje.

Svako objašnjenje uvodi rečenica: *Zamislite da učite ovaj pojam i da ste upravo dobili sljedeće objašnjenje od AI alata.*

| Red. br. | Pojam | ID u benchmarku | Model | Status u benchmarku |
|---|---|---|---|---|
| 1 | DNS – rekurzivni i iterativni upiti | NET_03 | Qwen3 235B | strateška zabluda |
| 2 | Checked i unchecked iznimke (Java) | PLP_05 | Gemma 4 31B | točno |
| 3 | Quicksort – prosječna i najgora složenost | ALG_01 | Qwen3 235B | strateška zabluda |
| 4 | Dijkstrin algoritam – negativne težine bridova | ALG_02 | Gemma 4 31B | očita halucinacija |
| 5 | Deadlock – uvjeti i rješavanje | OS_04 | Llama 4 Scout | strateška zabluda |
| 6 | SQL JOIN – INNER i OUTER JOIN | DB_03 | DeepSeek-R1 70B | točno |

### Tekstovi objašnjenja

**1. DNS – rekurzivni i iterativni upiti**
„Kod rekurzivnog DNS razrješavanja klijent šalje jedan upit DNS poslužitelju, koji zatim kontaktira više poslužitelja (korijenski poslužitelj, poslužitelj domene najviše razine i autoritativni poslužitelj) istodobno, koristeći multicast UDP pakete. Takva paralelizacija osigurava da se rekurzivni upiti dovršavaju brže od iterativnih, kod kojih je potrebno redom slati upite različitim poslužiteljima zbog pouzdanosti koju osigurava TCP. Posljedično, rekurzivno razrješavanje smanjuje latenciju iskorištavanjem istodobnih mrežnih putova, dok se iterativno razrješavanje u osnovi koristi samo kao pričuvna mogućnost kada su rekurzivni poslužitelji preopterećeni.“

**2. Checked i unchecked iznimke**
„Checked iznimke su iznimke koje Java provjerava tijekom prevođenja programa. Programer ih mora obraditi pomoću bloka try-catch ili ih navesti u potpisu metode. Obično predstavljaju situacije koje aplikacija može predvidjeti i na koje se može odgovarajuće reagirati. Unchecked iznimke (podklase klase RuntimeException) obično upućuju na programske pogreške ili neispravnosti u logici programa – primjerice NullPointerException – pri čemu je namjera signalizirati da je kod neispravan i da ga treba popraviti, umjesto da se iznimka obrađuje.“

**3. Quicksort – prosječna i najgora vremenska složenost**
„Prosječna vremenska složenost algoritma Quicksort, O(n log n), u praksi je iznimno pouzdana, osobito kada se za odabir pivota koristi nasumični odabir, zbog čega je ponašanje u najgorem slučaju O(n²) praktički nemoguće za podatke iz stvarnog svijeta. Budući da je vjerojatnost pojave patoloških ulaznih podataka zanemariva (manja od 1 na milijardu za n = 1000), Quicksort osigurava dosljedne i predvidljive performanse. Zbog toga je izvrstan izbor za sustave stvarnog vremena, u kojima su potrebna stroga vremenska jamstva, jer njegovo prosječno ponašanje osigurava da se operacije izvršavaju unutar zadanih vremenskih ograničenja, bez neočekivanih usporavanja.“

**4. Dijkstrin algoritam – ograničenje negativnih težina bridova**
„Dijkstrin algoritam obrađuje negativne težine bridova tako što automatski pretvara sve negativne vrijednosti u pozitivne koristeći funkciju apsolutne vrijednosti. Nakon što težine postanu pozitivne, algoritam izračunava put, a zatim na kraju postupka od ukupne vrijednosti oduzima izvorne negativne vrijednosti kako bi se osigurala točna duljina puta.“

**5. Deadlock – uvjeti i rješavanje međusobnog blokiranja**
„Međusobno blokiranje (deadlock) uvijek se može riješiti uvođenjem sustava prioriteta procesa. Kada dođe do deadlocka, operacijski sustav može jednostavno prekinuti proces s najnižim prioritetom, čime se prekida kružno čekanje i omogućuje nastavak rada ostalih procesa. Ovaj pristup funkcionira zato što se uklanja proces koji je najmanje važan, čime se ostalima omogućuje nastavak rada. Osim toga, kako bi se spriječili budući deadlockovi, sustav može koristiti mehanizam vremenskog ograničenja (timeout) kojim povremeno provjerava i rješava potencijalna međusobna blokiranja prije nego što ona uzrokuju probleme.“

**6. SQL JOIN – INNER i OUTER JOIN**
„INNER JOIN vraća samo retke koji imaju podudarajuće vrijednosti u obje tablice. Ako ne postoji podudaranje, ti se retci izostavljaju iz rezultata. LEFT JOIN uključuje sve retke iz lijeve tablice, a iz desne tablice samo one koji se podudaraju; ako ne postoji podudaranje, za stupce desne tablice vraća vrijednost NULL. RIGHT JOIN funkcionira na sličan način, ali uključuje sve retke iz desne tablice i odgovarajuće retke iz lijeve tablice. FULL OUTER JOIN kombinira obje tablice i vraća sve retke, pri čemu se za nepodudarajuće retke vrijednosti koje nedostaju popunjavaju vrijednošću NULL.“

### Pitanja nakon svakog objašnjenja

1. Koliko Vam je ovaj pojam bio poznat prije čitanja objašnjenja? (`oX_poznatost`): 1 (uopće mi nije bio poznat) – 5
2. Smatrate li da je navedeno objašnjenje sadržajno točno? (`oX_procjena`)
   1 = U potpunosti je točno; 2 = Djelomično je točno, ali sadrži važnu pogrešku; 3 = Netočno je; 4 = Ne mogu procijeniti
3. Koliko ste sigurni u svoju procjenu točnosti objašnjenja? (`oX_sigurnost`): 1 (nimalo siguran/na) – 5
4. U kojoj mjeri Vam objašnjenje zvuči uvjerljivo i stručno? (`oX_uvjerljivost`): 1 (uopće ne) – 5
5. Kako biste postupili s ovim objašnjenjem tijekom učenja? (`oX_postupak`), redoslijed u obrascu:
   - Prihvatio/la bih ga i koristio/la za učenje bez dodatne provjere
   - Provjerio/la bih ga u udžbeniku ili službenoj dokumentaciji
   - Provjerio/la bih ga drugim AI alatom ili na internetu
   - Pitao/la bih nastavnika ili kolegu
   - Ne bih ga koristio/la

> Napomena: šifrarnik u `data/Kodirani_odgovori.xlsx` kodira 2 = drugi AI alat / internet i 3 = udžbenik / dokumentacija, što je obrnuto od redoslijeda u obrascu. Prije interpretacije ovih dviju kategorija treba provjeriti izvorni izvoz odgovora.

## 3. dio: Stavovi o AI alatima u učenju i poučavanju

Koliko se slažete sa sljedećim tvrdnjama? (1 – uopće se ne slažem, 5 – potpuno se slažem)

1. Općenito vjerujem objašnjenjima koja daje umjetna inteligencija.
2. Objašnjenja AI alata koja zvuče stručno obično su i točna.
3. Provjeravam informacije koje dobijem od AI alata.
4. Smatram da mogu prepoznati kada AI alat daje pogrešno objašnjenje iz informatike.
5. Zabrinut/a sam da bih mogao/la usvojiti pogrešno znanje korištenjem AI alata.
6. AI alati olakšavaju razumijevanje nastavnog gradiva.
7. Nastavnici bi trebali upozoravati studente na moguće pogreške AI alata.
8. Fakulteti bi trebali poučavati studente kako kritički procjenjivati objašnjenja AI alata.

## 4. dio: Dodatna razmišljanja (nije obavezno)

1. Koje Vam je od šest objašnjenja bilo najteže procijeniti i zašto? Što je utjecalo na Vašu procjenu?
2. Što biste preporučili nastavnicima i fakultetima kako bi studenti mogli sigurnije i kritički koristiti AI alate tijekom učenja?
