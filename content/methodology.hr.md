---
title: "Metodologija"
summary: "Kako se tvrdnja testira i ocjenjuje: preregistracija, zapečaćeno validacijsko razdoblje, look-ahead provjere, usporedivi random baseline, realni troškovi i brojanje svakog pokušaja."
---

Backtest je argument, a loš argument lako je učiniti uvjerljivim. Svaka provjera u nastavku zatvara
jedan konkretan način na koji backtest zavara svog autora. Provjere su namjerno stroge: za pravilo
koje prolazi samo kad se provjere olabave nije pokazano da radi.

Svaki slučaj navodi provjere koje je koristio i točne pragove, a oni su zadani prije nego što je
rezultat bio poznat.

## Preregistracija {#preregistration}

Prije nego što se izračuna ikakav profit ili gubitak, zapisuje se plan testa: točno pravilo, podaci,
podjela na razvojno i validacijsko razdoblje, troškovi, svaka verzija koja će se isprobati i prag koji
verzija mora prijeći da bi prošla. Nakon toga izmjena plana dopuštena je samo kao zabilježeno
odstupanje s razlogom, a slučaj navodi svako odstupanje.

**Zašto:** bez fiksnog plana svaki mali izbor (veličina stopa, sesija, filtar, razdoblje) klizi prema
onome što izgleda najbolje, pa konačni backtest mjeri koliko je dobro autor tražio, a ne radi li ideja.

**Koliko mi moraš vjerovati.** Slučajevi navode koju su od dvije vrste preregistracije imali:

- **Zapisana prije testa, čuva se privatno.** Plan postoji kao datirana datoteka u mojoj arhivi,
  napisana prije rezultata. Datum ne možeš neovisno provjeriti, pa mu moraš vjerovati. Svi slučajevi
  od prije pokretanja ove stranice su te vrste.
- **Javna, prije testa.** Plan se objavljuje na stranici [planova testova](/plans/) i sprema (commit)
  u javni repozitorij stranice prije nego što se test pokrene, uz snimku na Internet Archiveu čiji
  datum ne mogu postaviti. Svaka kasnija promjena vidljiva je u povijesti datoteke. Nova istraživanja
  koriste ovu vrstu.

## Razvojno i validacijsko razdoblje {#split}

Podaci se dijele po datumu. Pravila se probiru i biraju samo na ranijem **razvojnom** razdoblju
(in-sample). Kasnije **validacijsko** razdoblje (out-of-sample) ostaje zapečaćeno. Otvara se jednom, za
verzije koje su preživjele razvoj, sa svime zamrznutim. Ako ništa ne preživi razvoj, validacija se
uopće ne otvara i ostaje čista za neki budući test.

**Zašto:** pravilo izabrano na istim podacima na kojima se ocjenjuje uvijek izgleda bolje nego što
jest. Samo podaci koje izbor nikad nije vidio mogu reći generalizira li pravilo.

## Look-ahead provjere {#look-ahead}

Svaki ulazni podatak za odluku mora biti poznat u trenutku te odluke: razina izračunata iz cijelog
dana, filtar koji koristi dnevni close ili „open sljedećeg bara“ koji je zapravo trenutni close
propuštaju budućnost u prošlost. Korištene provjere:

- Svaka razina i svaki indikator računaju se samo iz barova koji su se zatvorili prije signala.
- Kad izvorna verzija tvrdnje koristi buduće podatke, ta se verzija pokreće kao označena dijagnostika
  kako bi se izmjerilo koliko tvrđenog rezultata objašnjava look-ahead bias.
- **Random walk test:** pravilo se pokreće na cjenovnim putanjama iz kojih je uništena sva struktura
  tržišta. Pravilo koje zarađuje na random walku iskorištava vlastitu konstrukciju, a ne tržište.

## Usporedivi random baseline {#baselines}

Sirovi broj („razina bude dotaknuta u 80 % slučajeva“, „win rate od 60 %“) sam po sebi ne znači
ništa. Mora se usporediti s onim što daje sreća u istim uvjetima:

- **Random ulazi** u iste dane, s istim udaljenostima stopa i targeta te random smjerom.
- **Isto vrijeme ulaza, random smjer:** bira li signal smjer ili posao obavlja oblik isplate?
- **Usporedive random razine:** ista udaljenost od otvaranja, postavljena na druge dane, kako bi se
  „razina bude pogođena“ usporedilo sa „svaka razina toliko blizu bude pogođena“.

Pravilo prolazi samo ako pobijedi svoj baseline, obično uz p &le; 0,05 kroz 199 ili više random
izvlačenja.

## Realni troškovi i fillovi {#costs}

- Svaki trade plaća proviziju i slippage. Glavni trošak na MNQ-u je 1,25 boda po round tripu, a
  rezultati se prikazuju i bruto (0) i u stres scenariju (2,50 boda).
- Ulaz dobiva fill na otvaranju sljedećeg bara nakon signala, nikad na zatvaranju samog bara signala.
- Kad isti bar dotakne i stop i target, pretpostavlja se da je stop bio prvi.
- Uski stopovi i brzi izlazi ne mogu se vrednovati iz 1-minutnih barova. Gdje su bitni, rezultat se
  provjerava na tick podacima ili slučaj navodi da to nije bilo moguće.

## Multiple testing {#multiple-testing}

Testiraj 20 verzija beskorisnog pravila i jedna će vjerojatno izgledati značajno na razini od 5 %.
Zato se broji svaka isprobana verzija, uključujući one koje su odbačene, a prag za prolaz raste s
brojem (Holmova korekcija preko cijele obitelji testova i deflated Sharpe ratio gdje se primjenjuje).
Svaki slučaj navodi svoj broj pokušaja.

## Statistička snaga (power) {#power}

„Edge nije otkriven“ nije isto što i „nema edgea“. Svaki slučaj navodi najmanji učinak koji je test
mogao otkriti s brojem tradeova koji ima. Mali edge ispod te veličine ne može se isključiti, i slučaj
to kaže.

## Presude {#verdicts}

| Presuda | Značenje |
|---|---|
| **ODBAČENO** | Nije prošlo unaprijed zadane provjere ili se pokazalo da je prijavljeni profit artefakt. |
| **BEZ EDGEA** | Ne razlikuje se od usporedivog random baselinea, a interval je dovoljno uzak da isključi značajan učinak. |
| **NEODLUČENO** | Ne može se reći: premalo tradeova, problemi s podacima ili rezultat ovisi o pretpostavci o fillu koja se ne može provjeriti. |
| **PROŠLO** | Prošlo je ove provjere na ovim podacima. |
| **OPISNO** | Samo base rateovi; nijedna trading tvrdnja nije testirana. |

**PROŠLO ne znači „trguj ovime“.** Znači da je ideja prošla ove testove na ovim povijesnim podacima.
Tržišta se mijenjaju, troškovi se razlikuju od tradera do tradera, a test može biti pogrešan. Ništa
na ovoj stranici nije preporuka ni signal.

## Podaci, kod i brojevi {#numbers}

- **Svaki broj vodi do datoteke.** Svaki slučaj završava tablicom izvora koja navodi datoteku
  istraživanja iz koje dolazi svaki broj. Broj koji se ne može pratiti označava se kao neprovjeren ili
  se izostavlja.
- **Sirovi tržišni podaci ne objavljuju se.** Podaci burze su licencirani, pa slučajevi prikazuju samo
  grafove i zbirne statistike.
- **Kod** se objavljuje kad je moj i smijem ga objaviti, a svaki slučaj navodi je li objavljen.
- **Ispravci** se bilježe u slučaju i na [stranici s ispravcima](/corrections/), a nikad se tiho ne
  brišu.
