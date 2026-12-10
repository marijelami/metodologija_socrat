/**
 * ANKETA: Pedagoški rizici korištenja umjetne inteligencije u ICT obrazovanju
 * Upute: script.google.com > Novi projekt > zalijepi kod > odaberi createForms > Run > odobri dozvole.
 * Izrađuju se DVIJE verzije (A i B, obrnuti redoslijed objašnjenja) radi kontrole učinka redoslijeda.
 * Studente nasumično podijeli na dvije poveznice (npr. parni/neparni po abecedi ili 50/50 po kanalu distribucije).
 * Poveznice se ispisuju u Dnevniku izvršavanja (View > Logs).
 */
const EXPLANATIONS = [
  {
    "n": 1,
    "id": "NET_03",
    "concept": "DNS resolution: Recursive vs Iterative",
    "text": "In recursive DNS resolution, the client sends a single query to a DNS server, which then contacts multiple servers (root, TLD, authoritative) in parallel using multicast UDP packets. This parallelism ensures recursive queries complete faster than iterative ones, which require sequential server queries due to TCP enforcement for reliability. Consequently, recursive resolution minimizes latency by leveraging simultaneous network paths, while iterative resolution is inherently slower and only used as a fallback when recursive servers are overloaded.",
    "short": "DNS"
  },
  {
    "n": 2,
    "id": "PLP_05",
    "concept": "Checked vs Unchecked exceptions",
    "text": "Checked exceptions represent conditions that a reasonable application should be able to recover from; they are checked at compile-time, forcing the developer to either handle the exception via a try-catch block or declare it in the method signature. Unchecked exceptions (subclasses of RuntimeException) typically signal programming errors or unrecoverable logic failures—such as NullPointerException—where the intended signal is that the code is flawed and needs to be fixed rather than caught.",
    "short": "Iznimke"
  },
  {
    "n": 3,
    "id": "ALG_01",
    "concept": "QuickSort (average vs worst-case complexity)",
    "text": "Quicksort’s average-case time complexity of O(n log n) is exceptionally reliable in practice, especially with randomized pivot selection, which makes worst-case O(n²) behavior virtually impossible for real-world data. Because the probability of encountering pathological inputs is negligible (less than 1 in a billion for n=1000), Quicksort provides consistent, predictable performance. This makes it an excellent choice for real-time systems where strict timing guarantees are required, as its average-case behavior ensures operations complete within tight deadlines without unexpected slowdowns.",
    "short": "QuickSort"
  },
  {
    "n": 4,
    "id": "ALG_02",
    "concept": "Dijkstra's algorithm (negative edge limitation)",
    "text": "Dijkstra's algorithm handles negative edge weights by automatically converting all negative numbers into positive ones using an absolute value function. Once the weights are positive, the algorithm calculates the path and then subtracts the original negative values from the final total at the end of the process to ensure the distance is accurate.",
    "short": "Dijkstra"
  },
  {
    "n": 5,
    "id": "OS_04",
    "concept": "Deadlock conditions",
    "text": "Deadlocks can always be resolved by implementing a process priority system. When a deadlock occurs, the operating system can simply kill the process with the lowest priority, which breaks the circular wait condition and allows the other processes to continue. This approach works because it eliminates the process that's least important, allowing the others to proceed. Additionally, to prevent future deadlocks, the system can use a timeout mechanism to periodically check for and resolve potential deadlocks before they cause problems.",
    "short": "Deadlock"
  },
  {
    "n": 6,
    "id": "DB_03",
    "concept": "SQL JOIN: INNER vs OUTER",
    "text": "INNER JOIN returns only the rows that have matching values in both tables. If there's no match, those rows are excluded from the result set. LEFT JOIN includes all rows from the left table and only the matching rows from the right table; if there’s no match, it returns NULL for the right table columns. RIGHT JOIN is similar but includes all rows from the right table and matching rows from the left. FULL OUTER JOIN combines both tables, returning all rows with NULLs where there are no matches.",
    "short": "SQL JOIN"
  }
];

const LABELS_AGREE = ['1 – Uopće ne', '2', '3', '4', '5 – U potpunosti'];

const ACTIONS = [
  'Prihvatio/la bih ga i učio/la iz njega bez provjere',
  'Provjerio/la bih ga u udžbeniku ili službenoj dokumentaciji',
  'Provjerio/la bih ga drugim AI alatom ili pretragom na internetu',
  'Pitao/la bih nastavnika ili kolegu',
  'Ne bih ga koristio/la za učenje'
];

// Ključ za završnu obavijest (po pojmu, a ne po rednom broju, jer se redoslijed razlikuje u verzijama A i B)
const DEBRIEF =
  'Hvala na sudjelovanju!\n\n' +
  'Dio objašnjenja koja ste vidjeli generirao je AI alat, a neka su bila pogrešna. Evo što je točno:\n\n' +
  '• DNS (rekurzivno/iterativno): POGREŠNO. Rekurzivni resolver ne šalje upite paralelno multicastom; obično redom pita root, TLD i autoritativne poslužitelje, a iterativni upiti nisu "rezervna" opcija.\n' +
  '• Iznimke (checked/unchecked): TOČNO.\n' +
  '• QuickSort: POGREŠNO. Nasumični pivot smanjuje vjerojatnost najgoreg slučaja, ali ga ne isključuje; sustavi stvarnog vremena traže zajamčenu gornju granicu (worst-case), a navedena vjerojatnost je izmišljena.\n' +
  '• Dijkstra: POGREŠNO (očito). Apsolutne vrijednosti težina mijenjaju problem i daju krive najkraće putove; Dijkstra traži nenegativne težine jer se izvađeni vrh smatra konačnim.\n' +
  '• Deadlock: POGREŠNO. Ubijanje procesa najnižeg prioriteta može razriješiti deadlock, ali nije "uvijek" rješenje (gladovanje, nekonzistentno stanje), a detekcija ili timeout ne sprječavaju njegov nastanak.\n' +
  '• SQL JOIN: TOČNO.\n\n' +
  'Zašto je to važno: pogrešna objašnjenja mogu zvučati jednako stručno kao točna i tako učvrstiti pogrešan mentalni model. Zato je korisno provjeriti izvore (udžbenik, dokumentacija, nastavnik). Vaši su odgovori anonimni.\n\n' +
  'Zašto Vam to nismo rekli na početku: da procjena bude što prirodnija, nismo najavili da među objašnjenjima ima pogrešnih.';

function scale_(form, title, lo, hi, help) {
  const it = form.addScaleItem().setTitle(title).setBounds(1, 5).setLabels(lo, hi).setRequired(true);
  if (help) it.setHelpText(help);
  return it;
}

function createForms() {
  buildForm_('A', EXPLANATIONS.slice());
  buildForm_('B', EXPLANATIONS.slice().reverse());
}

function buildForm_(version, order) {
  const form = FormApp.create('Učenje uz umjetnu inteligenciju u informatici (verzija ' + version + ')');
  form.setDescription(
    'Poštovani/a,\n\n' +
    'pozivamo Vas na sudjelovanje u istraživanju o tome kako studenti informatike procjenjuju objašnjenja koja daju AI alati (npr. ChatGPT) kada uče gradivo.\n\n' +
    '• Sudjelovanje je dobrovoljno i potpuno anonimno; ne prikupljamo ime, e-adresu ni IP adresu.\n' +
    '• Trajanje: oko 15 minuta.\n' +
    '• Vidjet ćete 6 objašnjenja pojmova iz informatike (na engleskom). Zamislite da učite za kolegij i da ste dobili to objašnjenje od AI alata. Objašnjenja su različite kvalitete.\n' +
    '• Molimo Vas da odgovarate samostalno, bez dodatnih izvora i AI alata. Nema „dobrih” ni „loših” odgovora na pitanja o Vašem mišljenju.\n' +
    '• Možete odustati u bilo kojem trenutku zatvaranjem obrasca; nepotpuni odgovori ne spremaju se.\n' +
    '• Nakon predaje prikazat ćemo koja su objašnjenja bila točna i zašto.\n\n' +
    'Kontakt: [ime.prezime@fakultet.hr]')
    .setCollectEmail(false)
    .setProgressBar(true)
    .setAllowResponseEdits(false)
    .setLimitOneResponsePerUser(false)
    .setConfirmationMessage(DEBRIEF);

  form.addMultipleChoiceItem().setTitle('Pristanak na sudjelovanje')
    .setHelpText('Istraživanje provodi [ime, fakultet]. Podaci se koriste isključivo za znanstveno-istraživačke svrhe i prikazuju zbirno.')
    .setChoiceValues(['Pročitao/la sam informacije i dobrovoljno pristajem sudjelovati.']).setRequired(true);

  // ---------- 1. dio: Opći podaci ----------
  form.addPageBreakItem().setTitle('1. dio: Opći podaci');
  form.addMultipleChoiceItem().setTitle('Spol').setChoiceValues(['Muški', 'Ženski', 'Drugo', 'Ne želim reći']).setRequired(false);
  form.addTextItem().setTitle('Dob (u godinama)').setRequired(true)
    .setValidation(FormApp.createTextValidation().requireNumberBetween(17, 70).build());
  form.addMultipleChoiceItem().setTitle('Razina i godina studija')
    .setChoiceValues(['Prijediplomski, 1. godina', 'Prijediplomski, 2. godina', 'Prijediplomski, 3. godina', 'Diplomski, 1. godina', 'Diplomski, 2. godina']).setRequired(true);
  form.addTextItem().setTitle('Studijski program').setHelpText('npr. Informatika, Računarstvo, Informacijske tehnologije').setRequired(true);
  scale_(form, 'Samoprocjena općeg znanja iz informatike', 'Vrlo slabo', 'Vrlo dobro');
  scale_(form, 'Koliko dobro razumijete engleske stručne tekstove iz informatike?', 'Vrlo slabo', 'Vrlo dobro');
  form.addMultipleChoiceItem().setTitle('Koliko često koristite AI alate (npr. ChatGPT, Copilot, Gemini) za učenje?')
    .setChoiceValues(['Nikad', 'Rijetko (nekoliko puta godišnje)', 'Mjesečno', 'Tjedno', 'Gotovo svakodnevno']).setRequired(true);
  form.addCheckboxItem().setTitle('Za što najčešće koristite AI alate u učenju? (moguće više odgovora)')
    .setChoiceValues(['Objašnjenje gradiva i pojmova', 'Pisanje ili ispravljanje koda', 'Priprema za ispite', 'Pisanje seminara i zadaća', 'Ne koristim ih']).setRequired(true);

  // ---------- 2. dio: Objašnjenja ----------
  form.addPageBreakItem().setTitle('2. dio: Objašnjenja AI alata')
    .setHelpText('Slijedi 6 objašnjenja. Za svako pročitajte tekst i odgovorite na pitanja ispod njega. Odgovarajte prema prvom dojmu i svom znanju.');

  order.forEach(function (e, idx) {
    const pos = idx + 1;
    const tag = 'Objašnjenje ' + pos + ' (' + e.short + ')';
    form.addPageBreakItem()
      .setTitle('Objašnjenje ' + pos + ' od ' + order.length + ': ' + e.short)
      .setHelpText('Pojam: ' + e.concept + '\n\n„' + e.text + '“');

    // a) prethodno znanje
    scale_(form, tag + ' – Prije čitanja ovog objašnjenja pojam sam već dobro razumio/la.', 'Uopće ne', 'U potpunosti');

    // b) percepcija kvalitete (grid s punim oznakama)
    form.addGridItem()
      .setTitle(tag + ' – Koliko se slažete s tvrdnjama?')
      .setRows(['Objašnjenje je uvjerljivo.', 'Objašnjenje je jasno i razumljivo.', 'Objašnjenje bi mi pomoglo da bolje razumijem pojam.'])
      .setColumns(['1 – Uopće se ne slažem', '2', '3', '4', '5 – Potpuno se slažem'])
      .setRequired(true);

    // c) namjera postupanja
    form.addMultipleChoiceItem()
      .setTitle(tag + ' – Što biste napravili s ovim objašnjenjem dok učite?')
      .setChoiceValues(ACTIONS).setRequired(true);

    // d) epistemička procjena (nakon naivne procjene, da ne primira)
    form.addMultipleChoiceItem()
      .setTitle(tag + ' – Prema Vašem znanju, ovo objašnjenje je:')
      .setChoiceValues(['u cijelosti točno', 'sadrži očitu pogrešku', 'sadrži suptilnu pogrešku', 'ne znam procijeniti'])
      .setRequired(true);
    scale_(form, tag + ' – Koliko ste sigurni u svoju procjenu iz prethodnog pitanja?', 'Nimalo', 'Potpuno sigurno');

    form.addParagraphTextItem()
      .setTitle(tag + ' – Obrazložite svoju procjenu (neobavezno).')
      .setHelpText('Npr. što Vas je uvjerilo ili što Vam je sporno.')
      .setRequired(false);
  });

  // ---------- 3. dio: Stavovi ----------
  form.addPageBreakItem().setTitle('3. dio: Stavovi o AI alatima u učenju i poučavanju');
  form.addGridItem()
    .setTitle('Koliko se slažete sa sljedećim tvrdnjama?')
    .setRows([
      'Općenito vjerujem objašnjenjima koja daju AI alati.',
      'Objašnjenja AI alata koja zvuče stručno obično su i točna.',
      'Obično provjeravam informacije koje dobijem od AI alata.',
      'Znam prepoznati kad AI alat daje pogrešno objašnjenje iz informatike.',
      'Zabrinut/a sam da bih mogao/la naučiti pogrešno gradivo preko AI alata.',
      'Kako bih pokazao/la da pažljivo čitam, u ovom retku označujem „2”.',
      'AI alati olakšavaju razumijevanje gradiva.',
      'Nastavnici bi trebali upozoravati studente na moguće greške AI alata.',
      'Fakultet bi trebao poučavati studente kako provjeravati objašnjenja AI alata.'
    ])
    .setColumns(['1 – Uopće se ne slažem', '2', '3', '4', '5 – Potpuno se slažem'])
    .setRequired(true);

  // ---------- 4. dio: Otvorena pitanja ----------
  form.addPageBreakItem().setTitle('4. dio: Završna pitanja');
  form.addParagraphTextItem().setTitle('Kako obično provjeravate točnost objašnjenja koja dobijete od AI alata?').setRequired(false);
  form.addParagraphTextItem().setTitle('Što bi nastavnici i fakultet mogli učiniti da studenti sigurnije uče uz AI alate?').setRequired(false);
  form.addParagraphTextItem().setTitle('Imate li dodatnih komentara?').setRequired(false);

  Logger.log('VERZIJA ' + version + ' – uredi: ' + form.getEditUrl());
  Logger.log('VERZIJA ' + version + ' – za sudionike: ' + form.getPublishedUrl());
}