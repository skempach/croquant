---
title: "Opening range breakout s trailing stopom od 5 bodova: Sharpe 7 na 1-minutnim barovima, gubitak na stvarnim tickovima"
date: 2026-12-09
tested: 2026-12-04
slug: orb-trailing-stop
claim: "Udžbenički opening range breakout na MNQ-u zarađuje, a uski trailing stop čini ga daleko boljim: 1-minutni backtest pokazuje da trailing stop od 5 bodova ima win rate od 58 % uz Sharpe ratio 7."
verdict: REJECTED
verdict_line: "Na 55 dana provjerenih stvarnim tickovima 1-minutni barovi precjenjuju trailing stop od 5 bodova za 10,64 boda po tradeu. Na tickovima zarađuje 0,12 boda prije troškova, a nakon njih gubi."
summary: "1-minutni backtest opening range breakouta s trailing stopom od 5 bodova pokazuje Sharpe ratio 7,14 i max drawdown od 156 $ kroz sedam godina. Ponovljen na stvarnim tick podacima, edge nestaje: barovi skrivaju sitne oscilacije cijene koje izbacuju uski trailing stop."
market: "MNQ futures"
data: "MNQ 1-minutni barovi, 1.858 dana RTH sesije, 2019-09-13 do 2026-12-03 (36 dana popunjeno iz NQ-a, istog indeksa). Provjera tickovima: 55 tradeova na NQ ili MNQ tick podacima, 2026-08-24 do 2026-12-02. Nijedno razdoblje nije zapečaćeno."
source:
  name: "Udžbenički opening range breakout, testiran na vlastitu inicijativu"
  url: ""
  note: ""
preregistration:
  status: internal
  date: 2026-12-04
  note: "Izlazi, udaljenosti trailing stopa, troškovi i provjera tickovima zadani su prije nego što je izračunat ikakav profit"
trials: "60 redaka: 4 duljine opening rangea puta 15 izlaza. Samo 32 retka sa stopovima od 50 bodova ili više mogu se izmjeriti na 1-minutnim barovima"
failure-modes: ["bar-resolution"]
code: "Još nije objavljen."
toc: true
ticker: "ORB trail 5 bod."
readout:
  value: "+10,64"
  label: "boda po tradeu koje 1-minutni barovi dodaju trailing stopu od 5 bodova"
figures:
  - label: "1-minutni backtest, stop 5 bod."
    value: "Sharpe 7,14"
    note: "+9,09 $ po tradeu nakon troškova, t 19,39, max drawdown 156 $ kroz 1.857 tradeova"
    alarm: true
  - label: "Istih 55 dana, 1-minutni barovi"
    value: "+10,76 bod."
    note: "po tradeu prije troškova, kako to vide barovi"
    alarm: true
  - label: "Istih 55 dana, stvarni tickovi"
    value: "+0,12 bod."
    note: "po tradeu prije troškova: -1,76 $ nakon troškova"
  - label: "Obični breakout, držan do zatvaranja"
    value: "-7,02 $"
    note: "po tradeu nakon troškova, 15-minutni range, t -0,85"
---

Sharpe ratio 7,14. Sedam godina bez drawdowna većeg od dobre večere za dvoje (156 $). Ako si na
internetu vidio takve screenshotove, ovaj slučaj je za tebe, jer sam jedan napravio i sam, običnim
backtestom, nitko nije varao, a ipak je bio pogrešan. U nastavku: odakle je došao profit, provjera koja
ga je razotkrila i kako tu provjeru pokrenuti na svom backtestu.

## Tvrdnja i odakle dolazi

Opening range breakout (ORB) jedan je od najstarijih setupa u intraday tradingu. Označi high i low
prvih minuta RTH sesije. Kupi ako cijena probije iznad rangea, prodaj ako probije ispod, i drži. Htio
sam znati radi li udžbenička verzija na MNQ-u i poboljšava li je trailing stop.

Tvrdnja na ovoj stranici je ono što je prvi backtest naizgled govorio: **trailing stop od 5 bodova**
pretvara breakout u gotovo savršenu strategiju. Kroz sedam godina pokazuje Sharpe ratio 7,14, win rate
od 58,3 % i drawdown koji nikad ne prijeđe 156 $. Takvi se brojevi na internetu objavljuju svaki
tjedan. Ovaj slučaj pokazuje odakle dolaze.

## Što je testirano

- **Tržište:** MNQ (Micro E-mini Nasdaq-100 futures), jedan ugovor, RTH sesija od 09:30 do 16:00 ET.
- **Opening range:** high i low prvih 15 minuta (glavna verzija); pokrenuti su i rangeovi od 5, 30 i
  60 minuta.
- **Ulaz:** buy stop jedan tick iznad rangea ili sell stop jedan tick ispod. Vrijedi onaj koji je
  dotaknut prvi, jedan trade dnevno, ulazi do 15:00 ET.
- **Izlazi, svaki pokrenut zasebno:** držanje do zatvaranja; klasični stop na drugoj strani rangea;
  ili trailing stop 5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150 ili 200 bodova iza najbolje cijene
  od ulaska. Sve što je još otvoreno zatvara se na kraju sesije.
- **Troškovi:** 2,00 $ po round tripu (provizija plus jedan tick slippagea na svakoj strani). Stres
  scenarij koristi 3,00 $ (dva ticka po strani).
- **Kako se čita 1-minutni bar:** bar ne pokazuje je li prvi došao njegov high ili low. Glavni model
  pretpostavlja da je rastući bar išao open, low, high, close, a padajući open, high, low, close. Oba
  fiksna redoslijeda pokrenuta su i kao granice.

## Provjere, zadane prije testa

Plan je napisan prije nego što je izračunat ikakav profit. Uključivao je korak koji je odlučio ovaj
slučaj: ponovno pokretanje pravila na stvarnim tick podacima za svaki dan za koji su tickovi bili
dostupni.

| Provjera | Što je plan zadao | Ispunjeno? |
|---|---|---|
| Prvo pravila | Ulaz, svi izlazi, udaljenosti trailing stopa i troškovi, zapisani prije ikakvog rezultata | Da |
| Stvarni troškovi | 2,00 $ po tradeu, plus stres scenarij od 3,00 $ | Da |
| Provjera modela fillova | Ista pravila na stvarnim tickovima, uspoređena s 1-minutnim barovima izgrađenima iz tih tickova | Da, 55 tradeova |
| Broji svaki pokušaj | Svih 60 redaka prikazano, uz upozorenje da najbolji od mnogo redaka nije dokaz | Da |
| Pobijedi sreću | Nema random usporedbe: t-statistike mjere se prema nuli | **Ne** |
| Zapečaćeni podaci | Nema: korištene su sve godine, podijeljene samo na 2019-2022 i 2023-2026 | **Ne** |

Zadnje dvije provjere nedostaju, zbog čega je ovo istraživanje slabije od ostalih na ovoj stranici.
To ne utječe na presudu: profit uskog trailing stopa pada već na samoj provjeri fillova.

## Rezultati

**Barovi izmišljaju profit.** Na 55 dana s tick podacima isti su ulazi pokrenuti dvaput: jednom na
stvarnom slijedu trgovanja, a jednom na 1-minutnim barovima izgrađenima iz tih istih tickova. S
trailing stopom od 5 bodova barovi pokazuju +10,76 boda po tradeu. Tickovi pokazuju +0,12.

{{< chart svg="tick-days.svg" data="tick-days.csv" caption="Kumulativni zbroj za trailing stop od 5 bodova kroz 55 dana provjerenih stvarnim tickovima (2026-08-24 do 2026-12-02), bodovi prije troškova. Crveno: model 1-minutnih barova. Crno: stvarni slijed tickova, isti ulazi, isto pravilo. Tablica podataka navodi rezultat svakog dana." >}}

{{< chart svg="bar-error.svg" data="bar-error.csv" caption="Prosječna greška modela 1-minutnih barova prema stvarnim tickovima, u bodovima po tradeu, 15-minutni opening range, 55 tradeova (2026-08-24 do 2026-12-02). Crveno: trailing stopovi ispod 50 bodova, gdje su barovi pogrešni. Crno: 50 bodova i više, gdje se barovi i tickovi slažu na 0,02 boda." >}}

| Trailing stop | Barovi, bod./trade | Tickovi, bod./trade | Barovi precjenjuju za |
|---|---:|---:|---:|
| 5 bod. | +10,76 | +0,12 | **+10,64** |
| 10 bod. | +8,69 | +0,35 | +8,34 |
| 15 bod. | +5,09 | +1,10 | +3,98 |
| 20 bod. | +2,17 | -2,35 | +4,53 |
| 40 bod. | -2,03 | -6,14 | +4,11 |
| 50 bod. | -4,98 | -5,00 | +0,02 |
| 100 bod. | -13,57 | -13,59 | +0,02 |

Bodovi su prije troškova. Jedan MNQ bod vrijedi 2 $, pa je +0,12 boda +0,24 $ po tradeu, odnosno
-1,76 $ nakon 2,00 $ troškova. Tih 55 dana općenito je bilo loše razdoblje za breakout (držanje do
zatvaranja gubilo je 90,14 boda po tradeu), zbog čega je ovdje bitna mjera *greška*, a ne razina.

**Monte Carlo ga ne spašava.** Istraživanje nije pokrenulo nikakvu simulaciju, pa je jedna pokrenuta
za ovu stranicu iz istih 55 dana: 10.000 simulacija, svaka nasumično izvlači 55 dana s ponavljanjem
(bootstrap), da se vidi koliko bi rezultata moglo biti sreća izvlačenja. Prosjek modela barova ostaje
iznad nule u svakoj simulaciji (90 % simulacija između +7,75 i +14,00 boda). Na stvarnim tickovima
prosjek je na nuli prije troškova, a nakon 2,00 $ troškova ispod nule je u 93,6 % simulacija.

{{< chart svg="mc-tick.svg" data="mc-tick.csv" caption="Bootstrap 55 dana provjerenih tickovima, trailing stop od 5 bodova: prosječni bodovi po tradeu u 10.000 bootstrap simulacija (seed 20261209). Izračunato za ovu stranicu skriptom za grafove iz dnevne provjere tickovima iz istraživanja; prosjeci izvornih 55 dana (+10,76 i +0,12) odgovaraju datoteci s rezultatima istraživanja. Pedeset i pet dana je malen uzorak, zbog čega su rasponi za stvarne tickove široki." >}}

**I sigurnost je artefakt.** Kroz punih sedam godina t-statistika je vrlo velika točno ondje gdje
provjera tickovima kaže da su barovi pogrešni, a ispod 2 svugdje gdje su točni.

{{< chart svg="backtest-t.svg" data="backtest-t.csv" caption="t-statistika 1-minutnog backtesta po udaljenosti trailing stopa, 15-minutni opening range, 1.857 tradeova, 2019-09 do 2026-12, nakon troškova. Isprekidana linija je t = 2. Nijedan trailing stop koji barovi mogu točno izmjeriti ne doseže je." >}}

| Izlaz, 15-minutni range | $ po tradeu nakon troškova | t | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|
| Držanje do zatvaranja | -7,02 | -0,85 | -0,31 | 19.039 $ |
| Stop na drugoj strani rangea | +3,92 | +0,64 | +0,23 | 13.460 $ |
| Trailing stop 5 bod. (barovi pogrešni) | +9,09 | +19,39 | +7,14 | 156 $ |
| Trailing stop 10 bod. (barovi pogrešni) | +5,30 | +8,95 | +3,30 | 334 $ |
| Trailing stop 50 bod. | +3,22 | +1,37 | +0,50 | 3.458 $ |
| Trailing stop 100 bod. | +6,78 | +1,61 | +0,59 | 4.520 $ |
| Trailing stop 200 bod. | -3,52 | -0,57 | -0,21 | 12.013 $ |

**Na barovima je svaka puna godina profitabilna.** Upravo zato backtest toliko uvjerava: trailing stop
od 5 bodova zarađuje u svih sedam punih godina, a 54 $ gubi samo u četiri mjeseca 2019. Provjera
tickovima iznad kaže da ti brojevi nisu stvarni.

{{< chart svg="yearly.svg" data="yearly.csv" caption="Neto dolara po kalendarskoj godini za trailing stop od 5 bodova na 1-minutnim barovima, 1 MNQ, nakon 2,00 $ troškova, 15-minutni opening range. 2019. počinje 13. rujna, a 2026. završava 3. prosinca. Crveno jer su to brojevi modela barova, za koje provjera tickovima pokazuje da su pogrešni." >}}

## Zašto nije prošlo

Trailing stop od 5 bodova na MNQ-u stoji vrlo blizu cijene. Unutar jedne minute Nasdaq se često
pomakne gore-dolje za više od 5 bodova. Model barova vidi samo jedan čist pokret po baru, pa stop nikad
ne pogodi ono njihanje između; backtest knjiži najbolji dio svakog bara i preskače stop-outove.

Svi znakovi upozorenja bili su u backtestu: prosječno trajanje tradea od oko 2 minute, prosječni
dobitak od 20 $ prema prosječnom gubitku od 6 $ i drawdown od 156 $ kroz sedam godina. Fiksiranje
redoslijeda higha i lowa unutar svakog bara ne pomaže: uz bilo koji fiksni redoslijed barovi i dalje
precjenjuju trailing stop od 5 bodova za 9,19 boda. Samo stvarni tickovi pokazuju pravu putanju. Ovo je
[artefakt rezolucije barova](/failure-modes/bar-resolution/).

## Druga tumačenja

- **Obični breakout nema pouzdan edge.** Držana do zatvaranja, 15-minutna verzija gubila je 7,02 $ po
  tradeu. Duljina opening rangea mijenja predznak: 5 minuta zaradilo je +12,80 $, 30 minuta +7,71 $ i
  60 minuta +9,49 $, sve uz t ispod 1,6. Obična kupnja u 09:45 svaki dan i držanje do zatvaranja
  zaradila je +4,24 $ dnevno (t 0,51): long tradeovi breakouta jašu na uzlaznom trendu Nasdaqa, a
  short tradeovi mu se suprotstavljaju.
- **Najbolji redovi sa širokim stopom su ono što daje sreća.** Najbolji mjerljivi redak bio je
  30-minutni range s trailing stopom od 100 bodova: +8,95 $ po tradeu, t 2,21. Sljedeći je bio
  60-minutni range s klasičnim stopom: +12,45 $, t 2,01. Izabrani su iz 32 mjerljiva retka koja se
  kreću zajedno, a najbolji t od oko 2,2 je ono što izbor najboljeg od toliko redaka daje slučajno. S
  15-minutnim rangeom široki trailing stopovi stagniraju ili padaju od početka 2025.

## Kako to sam prepoznati

{{< spot >}}
- Znakovi upozorenja artefakta barova: rezultati koji su **sve bolji što je stop uži**, tradeovi koji
  traju minutu ili dvije, sitni gubici i nevjerojatno malen drawdown.
- Ako ti je stop samo nekoliko bodova od cijene, ponovno pokreni pravilo na **tick podacima**, makar i
  za nekoliko tjedana. Ovdje je bilo dovoljno 55 dana.
- Fiksiranje redoslijeda higha i lowa unutar svakog bara **ne** rješava problem: uz bilo koji fiksni
  redoslijed barovi su i dalje precjenjivali trailing stop od 5 bodova za 9,19 boda. Samo tickovi
  pokazuju pravu putanju.

Svih deset pitanja: [provjeri svoj backtest](/checklist/).
{{< /spot >}}

## Što ovo ne isključuje

- **Mali edge sa širokim stopovima.** Redovi sa širokim trailing stopom blago su pozitivni. Bez random
  usporedbe ili zapečaćenih podataka mogu se računati samo kao ideje za nov, preregistriran test, a ne
  kao rezultati.
- **Pravi dugoročni rezultat uskih trailing stopova.** Provjera tickovima pokriva 55 tradeova kroz oko
  tri mjeseca. Pokazuje da je 1-minutni rezultat pogrešan, a ne koliko bi uski stopovi zaradili kroz
  sedam godina tickova. Na provjerenim danima trailing stopovi od 5 i 10 bodova zarađivali su manje od
  pola boda po tradeu prije troškova.
- **Druge verzije breakouta:** druga tržišta, filtre na ulazu ili izlaze koji ne ovise o putanji unutar
  minute.

## Odstupanja od plana

Dva, oba o tome kako je plan napisan, a ne kako je proveden.

- **Probir u planu bio je prelabav.** Kaže da se redak „računa kao zanimljiv“ ako je pozitivan u obje
  polovine i nakon stres troška. 27 od 32 mjerljiva retka prolazi taj probir, uglavnom jašući na
  uzlaznom trendu, pa ne razdvaja ništa. Ovdje je naveden, ali se ne koristi kao provjera.
- **Broj redaka u planu se ne slaže.** Plan je očekivao 88 redaka (22 po duljini rangea). Rezultati
  sadrže 60 (15 po duljini rangea), a razlika se nije mogla uskladiti iz datoteka istraživanja. Ova
  stranica navodi 60 redaka koji postoje.

## Izvori svih brojeva

Svi brojevi dolaze iz plana, izvještaja i automatski generiranih rezultata istraživanja, koje je
napisao njegov kod 2026-12-04.

| Broj(evi) | Izvor |
|---|---|
| Pravila, izlazi, udaljenosti trailing stopa, troškovi, model redoslijeda unutar bara, probir iz plana i njegovih 88 redaka | hypotheses.md |
| 1.858 dana, raspon datuma, 36 dana iz NQ-a | results_auto.md, zaglavlje; report.md |
| 15-minutna tablica: $ po tradeu, t, Sharpe, drawdown, win rate 58,3 %, trajanje 2 minute, prosječni dobitak i gubitak | results_auto.md, Opening range 15 min |
| Držanje do zatvaranja za 5, 30 i 60 minuta; najbolji redovi +8,95 $ (t 2,21) i +12,45 $ (t 2,01) | results_auto.md, tablice ostalih rangeova; report.md, točke 1 i 4 |
| Kupnja u 09:45 i držanje: +4,24 $ dnevno, t 0,51 | results_auto.md, Context |
| Provjera tickovima: 55 tradeova, barovi i tickovi po trailing stopu, greške, granica 9,19, držanje do zatvaranja -90,14 | results_auto.md, Check of the 1-min bar model |
| -1,76 $ nakon troškova za trailing stop od 5 bodova na tickovima | report.md, točka 2 |
| Datumi tickova 2026-08-24 do 2026-12-02 | tick_check.csv, prebrojano |
| Provjera tickovima dan po dan i kumulativni zbrojevi (+591,75 i +6,50 boda) | tick_check.csv, redovi trailing stopa od 5 bodova |
| Rasponi Monte Carla, 100,0 %, 57,6 %, 6,4 % simulacija iznad nule | Izračunato za ovu stranicu iz tick_check.csv skriptom za grafove (10.000 bootstrap uzoraka, seed 20261209) |
| Neto $ po godini na 1-minutnim barovima | results_auto.md, Net $ per calendar year (OR 15 min) |
| 32 mjerljiva retka, najbolji t od oko 2,2 je slučajan, stagnacija ili pad od početka 2025. | report.md, točke 3 i 4 |
| 27 od 32 retka prolazi probir iz plana; 60 redaka u rezultatima | results_auto.md, prebrojano |

## Ispravci

Zasad nema. Ispravci se bilježe ovdje i na [stranici s ispravcima](/corrections/).
