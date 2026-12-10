---
title: "Dvadeset indikatora iz pet SSRN radova, intraday: 60 pokušaja, nijedan pobjednik"
date: 2026-12-10
tested: 2026-09-28
slug: ssrn-indicators-intraday
claim: "Tehnički indikatori koje su akademski radovi proučavali na dnevnim i mjesečnim podacima rade i na intraday grafovima: stavi ih na 5, 15 ili 30-minutne MNQ barove i zarađuju nakon troškova."
verdict: REJECTED
verdict_line: "Nijedno od 60 pravila nije prošlo na 2019.-2022. Najbolje je doseglo t = 1,67, ispod 2,3 koliko bi očekivano dala sama sreća. Grupa koja je izgledala najbolje, testirana jednom na zapečaćenim godinama 2023.-2026., gubila je novac."
summary: "Dvadeset indikatora iz pet SSRN radova, svaki pokrenut sa zadanim postavkama na 5, 15 i 30-minutnim MNQ barovima: 60 pravila. Nijedno nije prošlo. Šest najboljih trend sustava, izabranih naknadno i testiranih jednom na zapečaćenim podacima, u pet od šest slučajeva postalo je gubitničko. Školski primjer kako najbolji od mnogo pokušaja izgleda bolje nego što jest."
market: "MNQ futures"
data: "MNQ 1-minutni barovi spojeni u 5, 15 i 30-minutne barove, trading samo tijekom RTH. Razvojno razdoblje 2019-09-13 do 2022-12-30 (830 sesija). Validacijsko razdoblje 2023-01-03 do 2026-09-18, otvoreno jednom za jedan dodatni test."
source:
  name: "Pet radova na SSRN-u, navedenih u nastavku"
  url: ""
  note: ""
preregistration:
  status: internal
  date: 2026-09-28
  note: "Pravila, troškovi, podjela podataka i pragovi za prolaz zapisani su prije nego što je izračunat ikakav povrat; dodatni test zapisan je prije otvaranja zapečaćenih godina"
trials: "62: 20 indikatora × 3 veličine bara na razvojnom razdoblju, plus 2 portfelja testirana jednom na zapečaćenom razdoblju"
failure-modes: ["multiple-testing"]
code: "Još nije objavljen."
toc: true
ticker: "SSRN indikatori"
readout:
  value: "0 / 60"
  label: "pravila je prošlo; grupa koja je izgledala najbolje zatim je pala na zapečaćenim podacima"
figures:
  - label: "Najbolje od 60 pravila"
    value: "t = 1,67"
    note: "PI-DMC na 30-minutnim barovima, +7,79 bodova dnevno nakon troškova"
    alarm: true
  - label: "Potrebno za prolaz"
    value: "t ≈ 2,94"
    note: "Holmova korekcija preko 60 testova; sama sreća daje oko 2,3"
  - label: "Šest najboljih trend sustava, 2019.-2022."
    value: "+5,82 bod./dan"
    note: "godine na kojima su izabrani (in-sample)"
    alarm: true
  - label: "Istih šest, zapečaćeno 2023.-2026."
    value: "-2,97 bod./dan"
    note: "t -0,55; pet od šest gubilo je novac"
---

Pet radova na SSRN-u, dvadeset indikatora s akademskim pedigreom, tri timeframea: šezdeset prilika da
se pronađe nešto što radi intraday. Testiraj šezdeset stvari i jedna će slučajno izgledati dobro.
Pravo je pitanje koliko dobro izgleda „slučajno“. Ovdje je najsretnije od šezdeset prošlo lošije nego
što bi predvidjela sama sreća: šezdeset lističa lota, a ni najbolji nije dobio. Onda sam pokušao
spasiti grupu koja je izgledala najbolje, a zapečaćene godine su dovršile posao.

## Tvrdnja i odakle dolazi

Mnogi traderi stavljaju indikatore s akademskim zaleđem na intraday grafove: MA crossovere,
momentum, RSI, breakoute iz kanala. Logika je: ako je rad pokazao da radi, trebalo bi raditi
i na mom 15-minutnom grafu. Ovaj test uzima indikatore iz pet radova na SSRN-u:

- Neely, Rapach, Tu i Zhou, [Forecasting the Equity Risk Premium: The Role of Technical
  Indicators](https://papers.ssrn.com/abstract=1787554): MA, momentum i volumen (OBV) pravila.
- Neely i Weller, [Intraday Technical Trading in the Foreign Exchange
  Market](https://papers.ssrn.com/abstract=189495): autoregresijsko pravilo za predviđanje.
- Moskowitz, Ooi i Pedersen, [Time Series Momentum](https://papers.ssrn.com/abstract=2089463):
  time-series momentum (TSMOM).
- Thomann, [dodatak](https://papers.ssrn.com/abstract=3246671) radu „Is Trading Indicator Performance
  Robust? Evidence from Scenario Building“: pravila RSI, CMO i CCI.
- Park i Irwin, [The Profitability of Technical Trading Rules in US Futures Markets: A Data Snooping
  Free Test](https://papers.ssrn.com/abstract=722264): dvanaest klasičnih trend-following sustava.

**Fer prema autorima:** nijedan rad ne tvrdi da ovi indikatori rade intraday na Nasdaq futuresima.
Većina proučava dnevne ili mjesečne podatke, a dva su i sama skeptična. Neely i Weller ne nalaze
višak povrata od intraday pravila kad se uračunaju troškovi i trading sati, a Park i Irwin nalaze da
tehnička pravila na američkim futuresima općenito nisu profitabilna kad se ispravi data snooping.
Ovdje se testira tvrdnja koju traderi rade kad te indikatore prenesu na intraday graf.

## Što je testirano

- **Tržište:** MNQ (Micro E-mini Nasdaq-100 futures), jedan ugovor, 2 $ po bodu.
- **Barovi:** 1-minutni barovi spojeni u 5, 15 i 30-minutne barove. Indikatori vide i overnight
  sesiju, ali trading se odvija samo tijekom RTH (09:30 do 16:00 ET), bez pozicije preko noći.
- **Pravila:** 20 indikatora sa zadanim postavkama, duljine brojane u barovima, bez podešavanja.
  Svaki na tri veličine bara: **60 pravila**.
- **Fillovi:** pozicija odlučena na closeu bara zauzima se na openu sljedećeg bara. Za neke sustave
  to je jedan bar kasnije nego u radovima, kako nijedan fill ne bi koristio cijenu koja još nije bila
  poznata.
- **Troškovi:** 1,25 boda po round tripu (provizija plus oko jedan tick slippagea), stres scenarij od
  2,50 boda i bez troškova.
- **Podjela:** razvojno razdoblje 2019-09-13 do 2022-12-30 za probir. Validacijsko razdoblje
  2023-01-03 do 2026-09-18 ostaje zapečaćeno.

## Provjere, zadane prije testa

| Provjera | Pravilo | Zašto ovako strogo |
|---|---|---|
| Zadano unaprijed | Plan napisan 2026-09-28, prije nego što je izračunat ikakav povrat | Izbor postavki nakon gledanja rezultata učini da gotovo sve izgleda dobro. |
| Broji svaki pokušaj | Holmova korekcija preko svih 60 pravila uz 10 % family-wise greške: oko t ≥ 2,94 | Uz 60 pokušaja najbolji izgleda značajno zbog sreće. |
| Stvarni troškovi | Pozitivno uz 1,25 boda po round tripu i dalje pozitivno uz 2,50 | Mali bruto edge nestaje u troškovima. |
| Stabilnost | Pozitivno u barem 2 od 3 pune godine 2020., 2021. i 2022. te barem 30 round tripova | Jedna dobra godina priča je o toj godini. |
| Pobijedi buy-and-hold | Na zapečaćenim godinama dio povrata koji se ne objašnjava običnim držanjem indeksa mora biti pozitivan (HAC t ≥ 1,645) | Pravilo koje je uglavnom long besplatno izgleda dobro na indeksu koji raste. |
| Zapečaćeni podaci | 2023.-2026. otvara se jednom, samo za pravila koja prežive | Samo podaci koje izbor nikad nije vidio mogu ga ocijeniti. |

## Rezultati

**Ništa nije prošlo.** Nijedno od 60 pravila nije se ni približilo ljestvici, pa su prema planu
zapečaćene godine ostale zatvorene.

{{< chart svg="screen-t.svg" data="screen-t.csv" caption="t-statistika svakog pravila nakon 1,25 boda troškova po round tripu, razvojno razdoblje 2019-09 do 2022-12, poredano od najboljeg do najgoreg. Gornja isprekidana linija: t ≈ 2,94 potreban za prolaz uz 60 testova. Donja isprekidana linija: oko 2,3, najbolji t koji bi očekivano dala sama sreća iz 60 pokušaja. Najbolje pravilo doseglo je 1,67. Tablica podataka navodi svih 60 pravila." >}}

- **Najbolje nije bilo ni sretno.** PI-DMC na 30-minutnim barovima zarađivao je +7,79 bodova dnevno
  nakon troškova, uz t = 1,67. Za prolaz je trebalo oko 2,94, a uz 60 pokušaja najbolji t koji daje
  sama sreća je oko 2,3.
- **Troškovi pojedu malu bruto sklonost.** 49 od 60 pravila bilo je pozitivno prije troškova, a samo
  31 nakon.
- **Kratki barovi su najgori.** Brza pravila puno trguju i troškovi prevladaju. PI-PAR na 5-minutnim
  barovima zarađivao je +2,17 bodova dnevno prije troškova, a gubio 8,57 nakon, uz 8,6 round tripova
  dnevno.
- **Mean reversion gubi posvuda.** Thomannova pravila RSI i CMO gubila su na svakoj veličini bara, čak
  i prije troškova.
- **TSMOM je mjesečni efekt.** Intraday je zarađivao +3,06 bodova dnevno na 5-minutnim barovima (t
  0,61), +2,61 na 15-minutnim, a gubio 1,41 na 30-minutnim barovima.
- **Dva pravila bila su značajno negativna,** uglavnom zbog troškova: NRTZ OBV na 5-minutnim barovima
  (t -2,55) i Thomann RSI na 5-minutnim barovima (t -2,02). Klađenje na njihovu suprotnost bila bi
  nova ideja kojoj treba vlastiti test i podaci, pa se ovdje ne računa.

## Pokušaj spašavanja

Jedna se grupa istaknula kao najmanje loša: trend-following sustavi Parka i Irwina na 30-minutnim
barovima. Izabrati ih *nakon* gledanja rezultata upravo je zamka na koju ova stranica upozorava, pa se
to nije računalo kao nalaz. Umjesto toga, prije otvaranja zapečaćenih godina napisao sam novi plan s
dva portfelja koja se testiraju jednom na 2023.-2026.:

- **P6:** šest 30-minutnih Park-Irwin sustava s najboljim t na 2019.-2022. (izabrani nakon gledanja).
- **P12:** svih 12, bez izbora.

Plan je prije pokretanja zapisao i očekivanje: vjerojatno će pasti, jer je dobit 2019.-2022. došla
uglavnom iz 2022.

{{< chart svg="d-vs-v.svg" data="d-vs-v.csv" caption="Prosječni bodovi po danu nakon troškova za svaki od 12 Park-Irwin sustava na 30-minutnim barovima, 1 MNQ: 2019.-2022., gdje je izabrano njih šest (prazno), prema zapečaćenim godinama 2023-01 do 2026-09 (puno). Broj desno je rezultat na zapečaćenim godinama. Pet od šest izabranih sustava gubilo je novac na zapečaćenim godinama." >}}

| Portfelj | 2019.-2022. (in-sample) | 2023.-2026. | t | Prije troškova | Presuda |
|---|---:|---:|---:|---:|---|
| P6, šest izabranih sustava | +5,82 | **-2,97** | -0,55 | -0,96 | Pao |
| P12, svih 12 sustava | +2,69 | **-2,43** | -0,50 | -0,54 | Pao |

Bodovi po danu nakon 1,25 boda troškova, jedan ugovor podijeljen jednako na sustave. Oba portfelja
gube čak i prije troškova.

{{< chart svg="p6-curve.svg" data="p6-curve.csv" caption="Kumulativni zbroj bodova nakon troškova za oba portfelja, jedan ugovor podijeljen jednako na sustave, mjesec po mjesec od rujna 2019. do rujna 2026. Puna linija: P6, šest sustava izabranih na 2019.-2022. Isprekidana: P12, svih 12 bez izbora. Lijevo od isprekidane okomite linije su godine na kojima je izabrano šest sustava; desno su zapečaćene godine, pokrenute jednom. P6 je krajem 2022. stajao na +4.799, a završio na +2.053; P12 je završio na -28. Izračunato za ovu stranicu ponovnim pokretanjem vlastitog P&L koda istraživanja na njegovim spremljenim podacima; dnevni prosjeci točno odgovaraju izvještaju istraživanja." >}}

{{< chart svg="p6-years.svg" data="p6-years.csv" caption="Prosječni bodovi po danu nakon troškova portfelja P6, po kalendarskoj godini. Crveno: 2019. (od 13. rujna) do 2022., godine na kojima je izabrano šest sustava. Crno: zapečaćene godine 2023. do 2026. (do 18. rujna), pokrenute jednom. Većina in-sample profita je iz 2022." >}}

## Zašto nije prošlo

„Edge“ iz 2019.-2022. bio je jedna godina, 2022., plus izbor. Od 60 pravila nekoliko izgleda dobro
slučajno, a izabrati najbolja od njih znači izabrati najsretnija. To je
[multiple testing](/failure-modes/multiple-testing/): što više verzija isprobaš, to najbolja izgleda
bolje, bilo nečega ondje ili ne. Zapečaćene godine su pošten sudac i rekle su ne.

Indikatori dolaze i iz istraživanja na dnevnim i mjesečnim podacima. Preneseni na 5 ili 15-minutne
barove trguju nekoliko puta dnevno, a troškovi rastu sa svakim tradeom dok signal ne raste.

## Kako to sam prepoznati

{{< spot >}}
- **Prebroji svaku verziju**, uključujući veličine bara i postavke: 20 indikatora na 3 veličine bara
  je 60 testova, a ne 20.
- **Usporedi najbolji rezultat s onim što bi dala sreća.** Uz 60 pokušaja t od oko 2,3 očekuje se samo
  slučajno, pa „značajan“ t od 2 iz velike pretrage ne znači ništa.
- **Biraj na jednom razdoblju, ocjenjuj na drugom koje nisi gledao.** Šest najboljih sustava iz
  2019.-2022. gubilo je novac na 2023.-2026.
- **Provjeri prije i nakon troškova.** 49 od 60 pravila bilo je pozitivno prije troškova, a samo 31
  nakon.

Svih deset pitanja: [provjeri svoj backtest](/checklist/).
{{< /spot >}}

## Što ovo ne isključuje

- **Mali edge.** Nijedan preživjeli znači da nema edgea dovoljno velikog da se otkrije u oko 3,3
  godine podataka. To ne dokazuje da je edge točno nula.
- **Podešene postavke.** Testirane su samo zadane postavke, namjerno. Podešene verzije izgledale bi
  bolje na 2019.-2022., što je upravo overfitting koji plan izbjegava; njihov test trebao bi nove
  podatke.
- **Rezultate samih radova.** Ovo testira samo intraday upotrebu na MNQ-u, a ne dnevne i mjesečne
  rezultate koje radovi navode.
- **Kašnjenje filla.** Zauzimanje pozicije jedan bar kasnije nego u radovima malo šteti nekim
  sustavima.

## Odstupanja od plana

U evidenciji odstupanja nema nijednog. Postoji jedan dodatak planu, napisan prije otvaranja
zapečaćenih godina: dva gornja portfelja, jasno označena kao izabrana nakon gledanja razvojnih
rezultata. Zapečaćene godine sada su potrošene, pa svakoj novoj ideji iz ove obitelji trebaju podaci
nakon 2026-09-18.

## Izvori svih brojeva

Svi brojevi dolaze iz plana, dodatka i izvještaja istraživanja, koje je napisao njegov kod 2026-09-28.

| Broj(evi) | Izvor |
|---|---|
| 20 indikatora i njihove postavke, 5, 15 i 30-minutni barovi, 60 pravila, RTH 09:30 do 16:00, izvršenje, troškovi od 1,25 i 2,50 boda, datumi podjele, sve provjere | PROTOCOL.md |
| 830 sesija; Holm traži oko t ≥ 2,94; najbolji t iz sreće oko 2,3; oko 3,3 godine | REPORT.md |
| Svih 60 pravila: bodovi dnevno, t, prije troškova, dvostruki troškovi, round tripovi; 49 i 31 od 60; najbolji 1,67, najgori -2,55, -2,02 | screen_D.md |
| P6 i P12, zapisano očekivanje, 62 pokušaja | PROTOCOL_V2.md |
| Rezultati P6 i P12, t, prije troškova, godine, svaki sustav na oba razdoblja | portfolio_V.md |
| Koji indikator dolazi iz kojeg rada; SSRN brojevi | SOURCE.md (bilješke istraživanja) |
| Kumulativni zbrojevi u linijskom grafu (+4.799, +2.053, -28) | Izračunato za ovu stranicu vlastitim P&L kodom istraživanja i spremljenim podacima; dnevni prosjeci točno odgovaraju portfolio_V.md |
| Nema odstupanja | DEVIATIONS.md |
| Što zaključuju sami radovi (bez navedenih brojeva) | Sažeci radova |

## Ispravci

Zasad nema. Ispravci se bilježe ovdje i na [stranici s ispravcima](/corrections/).
