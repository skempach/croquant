---
title: "Volume profile mean reversion: Sharpe 4 izgrađen na podacima iz kasnijeg dijela dana"
date: 2026-12-09
tested: 2026-09-30
slug: volume-profile-look-ahead
claim: "Uđi protiv breakouta iz jučerašnje value area, s targetom na današnjem point of controlu (POC), i ostvari Sharpe ratio blizu 4."
verdict: REJECTED
verdict_line: "0 od 12 verzija zarađuje nakon troškova. Profit iz rada dolazi od targeta koji koristi podatke iz kasnijeg dijela dana."
summary: "Rad navodi Sharpe 3,98 za mean reversion pravilo temeljeno na volume profileu. Na MNQ futuresima verzija kojom se zaista može trgovati gubi novac u svih 12 testiranih verzija; verzija iz rada pobjeđuje samo zato što se njezin target računa iz cijelog dana, a pobjeđuje i na random walk podacima."
market: "MNQ futures"
data: "MNQ 1-minutni barovi, RTH (redovno radno vrijeme). Razvojno razdoblje 2019-09-13 do 2022-12-30 (789 trading dana). Validacijsko razdoblje 2023-01-03 do 2026-09-18 ostalo je zapečaćeno."
source:
  name: "„Volume Profile Mean Reversion Strategy with Tape Speed Confirmation for Cryptocurrency Futures Markets“, samostalno objavljeni white paper, verzija 1.0, 2026-06-13"
  url: ""
  note: "javni zapis nije pronađen; PDF je u arhivi"
preregistration:
  status: internal
  date: 2026-09-30
trials: "12 preregistriranih verzija, plus označene dijagnostike koje nisu hipoteze"
failure-modes: ["look-ahead"]
code: "Objavljen: kod kakav je pokrenut, s testovima (bez podataka)"
code_path: "code/volume-profile-look-ahead"
toc: true
ticker: "Volume profile"
readout:
  value: "0 / 12"
  label: "verzija zarađuje nakon troškova"
figures:
  - label: "Tvrdnja iz rada"
    value: "Sharpe 3,98"
    note: "stop od 2 %, na simuliranim cijenama SOL-a"
  - label: "Verzija za trgovanje, MNQ"
    value: "-1,45 bod."
    note: "po tradeu nakon troškova, stop od 2 %, t = -0,93"
  - label: "Target iz rada, MNQ"
    value: "+19,83 bod."
    note: "po tradeu, ali target traži podatke iz kasnijeg dijela dana"
    alarm: true
  - label: "Target iz rada, random walk"
    value: "+16,49 do +29,05"
    note: "bodova po tradeu ondje gdje edge ne može postojati: dokaz look-ahead biasa"
    alarm: true
---

Sharpe ratio 3,98 i Monte Carlo koji **vjerojatnost profita** stavlja na **100,0 %**. Kad ti backtest
kaže da ne može izgubiti, obično je u pravu samo u jednom: već je vidio odgovore. Ova strategija trguje
predivno, pod uvjetom da znaš gdje će biti cijena s najviše volumena prije nego što dan završi. U
nastavku: kako je jedan redak backtesta to izveo, što ostaje kad se taj redak makne (gubitak, u svih 12
verzija) i kako svoj backtest provjeriti za istu grešku.

## Tvrdnja i odakle dolazi

Volume profile jedan je od najpopularnijih alata u intraday tradingu futuresima. Pokazuje koliko se
volumena istrgovalo na svakoj cijeni. Cijena s najviše trgovanja je **point of control (POC)**, a pojas
u kojem je oko 70 % volumena je **value area**, omeđena gornjom (VAH) i donjom granicom (VAL). Česta je
ideja da se cijena koja izađe iz jučerašnje value area obično u nju vraća.

Samostalno objavljeni white paper od 13. lipnja 2026. pretvara tu ideju u pravilo i testira ga na pet
godina SOL/USDT perpetual futuresa:

- **Long** kad cijena zatvori na ili ispod **jučerašnjeg VAL-a**, **short** na ili iznad **jučerašnjeg VAH-a**.
- Samo ako se slaže **tape speed** filtar (predznak momentuma kroz 5 barova pomnožen relativnim
  volumenom, izglađen, barem 0,5).
- **Target: današnji POC.** Fiksni postotni stop. Jedan trade dnevno, pozicija zatvorena na kraju dana.

Uz „optimalni“ stop od 2 % rad navodi win rate od 56,0 %, profit factor 2,83, **Sharpe ratio 3,98** i
+354,0 % neto kroz 1.701 trade. Njegov Monte Carlo (1.000 simulacija po 420 tradeova) daje medijan
konačnog povrata od **+2.511 %** i **100,0 % vjerojatnosti profita**.

## Crvene zastavice prije ikakvog testa

Ove točke upisane su u plan testa prije nego što je postojao ijedan rezultat, jer određuju što
pošten test *ne smije* kopirati.

1. **Podaci su sintetički.** Cijene SOL-a su simulirane (random walk model s fat tails i ugrađenim
   mean reversionom). Nijedno stvarno tržište nije testirano.
2. **Target koristi buduće podatke.** „Današnji POC“ računa se iz *cijelog* dana. Rad to i sam kaže
   (odjeljak 5.4, ograničenje 4) i naziva to „a subtle look-ahead bias“. U 10:30 nitko ne zna gdje će
   na kraju biti najprometnija cijena dana.
3. **Brojevi se ne slažu.** +354,19 % kroz 1.701 trade je +0,208 % po tradeu, ali tablica u radu kaže
   +0,843 %, a njegov Monte Carlo slaže veći broj. 424 stop-outa od 1.701 je 24,9 %, a ne navedenih
   28,6 %. Stop od 0,15 % ukupno gubi 470,59 %, a tablica mu pokazuje max drawdown od 0,00 %.

Zato test u nastavku koristi **kauzalni** target, POC barova istrgovanih *dosad tijekom dana*, koji je
poznat u trenutku signala. Verzija iz rada, s look-ahead targetom, pokreće se samo kao označena
dijagnostika, da se izmjeri koliko njezina rezultata objašnjava look-ahead.

## Što je testirano

- **Tržište:** MNQ (Micro E-mini Nasdaq-100 futures), 1 ugovor, RTH 09:30-16:00 ET. Signali na
  5-minutnim barovima, izlazi se provjeravaju na 1-minutnim barovima unutar svakog tradea.
- **Pravilo:** pravilo iz rada kako je napisano (ista konstrukcija profila: 50 binova, value area od
  70 %, isti tape speed filtar), osim što je target developing POC, odnosno POC koji se razvija
  tijekom dana.
- **Stopovi:** stopovi u radu su postotak kriptovalute s dnevnom volatilnošću od 8,49 %. Doslovno
  preneseni na MNQ, stop od 2 % gotovo nikad ne bi bio pogođen, pa je svaki stop prenesen **u
  jedinicama dnevne volatilnosti**. Stop od 2 % iz rada postaje 0,236 dnevne standardne devijacije,
  oko 45 MNQ bodova u razvojnom razdoblju.
- **Fillovi:** ulaz na otvaranju sljedećeg 5-minutnog bara nakon signala. Fill na targetu na prvi
  dodir. Kad isti 1-minutni bar dotakne i stop i target, **pretpostavlja se da je stop bio prvi**.
- **Troškovi:** 1,25 boda po round tripu kao glavni slučaj (oko 1,00 $ provizije plus jedan tick
  slippagea), uz 0 (bruto) i 2,50 (stres scenarij) prikazane uz njega.
- **12 verzija** zadano je unaprijed: devet veličina stopa iz rada (od 0,15 % do 5 %, gdje je stop od
  2 % glavni), stop od 2 % bez tape speed filtra, ATR stop (prijedlog samog rada) i verzija za
  24-satnu sesiju.

## Provjere, zadane prije testa

Verzija je morala proći **sve** ove provjere na razvojnom razdoblju prije nego što se smije otvoriti
validacijsko razdoblje.

| Provjera | Pravilo | Zašto ovako strogo |
|---|---|---|
| Preregistracija | Plan testa napisan 2026-09-30, prije nego što je izračunat ijedan povrat | Sprječava da pravila klize prema onome što izgleda dobro. Vidi [preregistraciju](/methodology/#preregistration). |
| Podjela na razvoj i validaciju | Probir samo na 2019-09 do 2022-12; razdoblje 2023-01 do 2026-09 otvara se jednom, samo za preživjele | Pravilo izabrano na istim podacima na kojima se ocjenjuje uvijek izgleda bolje nego što jest. |
| Multiple testing | Holmova korekcija na 10 % preko svih 12 verzija | Uz 12 pokušaja, jedan može izgledati dobro iz čiste sreće. Holm podiže ljestvicu na t-statistiku od oko 2,4. |
| Troškovi | Pozitivno nakon 1,25 boda **i** i dalje pozitivno uz 2,50 boda | Stvarni slippage na stop nalozima često je veći od jednog ticka. |
| Random kontrole | Pobijediti dvije random kontrole uz p &le; 0,05 (po 199 izvlačenja): random vrijeme i smjer u istom danu, te isto vrijeme s random smjerom, obje s istim udaljenostima stopa i targeta | Profit može doći od oblika stopa i targeta ili od trenda tržišta umjesto od signala. Signal mora pobijediti vlastiti oblik. |
| Stabilnost | Pozitivno u barem 2 od godina 2020., 2021. i 2022. | Jedna dobra godina nije edge. |
| Veličina uzorka | Barem 100 tradeova | Manje tradeova ne može odvojiti mali edge od šuma. |
| Look-ahead | Samo informacije dostupne na baru signala | Poanta ovog slučaja. |

## Rezultati

**Nijedna verzija nije prošla. 0 od 12.** Jedanaest od dvanaest gubi novac čak i *prije* troškova.

{{< chart svg="stop-sweep.svg" data="stop-sweep.csv" caption="Neto bodova po tradeu nakon troškova (1,25 boda) za svaku veličinu stopa iz rada, razvojno razdoblje 2019-09 do 2022-12, 1 MNQ. Crno: pravilo za trgovanje s kauzalnim targetom. Crveno: isti tradeovi usmjereni na target iz rada, s look-aheadom. Pređi mišem preko točke za t-statistiku i broj tradeova." >}}

| Verzija | Tradeovi | Neto bod./trade | t | Prije troškova | Win rate | p random kontrole |
|---|---:|---:|---:|---:|---:|---:|
| Stop 0,15 % | 620 | -2,34 | -5,32 | -1,09 | 12 % | 0,98 |
| Stop 0,3 % | 620 | -2,95 | -5,02 | -1,70 | 22 % | 0,99 |
| Stop 0,5 % | 620 | -1,64 | -1,89 | -0,39 | 33 % | 0,79 |
| Stop 0,75 % | 620 | -1,90 | -1,73 | -0,65 | 39 % | 0,92 |
| Stop 1 % | 620 | -2,17 | -1,71 | -0,92 | 46 % | 0,94 |
| Stop 1,5 % | 620 | -2,89 | -1,90 | -1,64 | 53 % | 0,965 |
| **Stop 2 % (glavna)** | 620 | **-1,45** | -0,93 | -0,20 | 59 % | 0,845 |
| Stop 3 % | 620 | -1,48 | -0,82 | -0,23 | 65 % | 0,79 |
| Stop 5 % | 620 | -4,96 | -2,25 | -3,71 | 67 % | 0,97 |
| Stop 2 %, bez tape speed filtra | 751 | -2,00 | -1,39 | -0,75 | 60 % | 0,885 |
| ATR stop | 620 | -1,66 | -1,05 | -0,41 | 54 % | 0,895 |
| 24-satna sesija | 709 | +0,07 | +0,05 | +1,32 | 59 % | 0,245 |

p random kontrole odnosi se na kontrolu s random vremenom i smjerom. Vrijednost blizu 1 znači da je gotovo svako random izvlačenje prošlo bolje od pravila.

Što tablica kaže:

- **Najbolja verzija je bacanje novčića.** Verzija za 24-satnu sesiju zarađuje +0,07 boda po tradeu,
  t = 0,05, i gubi novac uz stres trošak od 2,50 boda.
- **Pravilo bira lošije ulaze od slučaja.** Random ulazi s istim udaljenostima stopa i targeta u
  prosjeku donose oko +0,30 boda po tradeu uz stop od 2 %; pravilo u prosjeku donosi -1,45. Za
  jedanaest verzija u RTH p-vrijednosti random kontrole od 0,79 do 0,99 stavljaju pravilo blizu *dna*
  random distribucije.
- **Tape speed filtar ne pomaže.** Bez njega stop od 2 % gubi -2,00 umjesto -1,45.
- **Win rate raste sa stopom, od 12 % do 67 %, a profit ostaje negativan.** Rad pokazuje isti rast.
  Širi stop kupuje veći win rate uz veće gubitke; to je drugačiji oblik isplate, a ne edge.
- **Nijedna stabilna godina.** Stop od 2 % gubio je 2019., 2020. i 2021. (-0,7; -2,2 i -3,0 boda po
  tradeu) i zaradio +0,6 u 2022.

Budući da ništa nije preživjelo, **validacijsko razdoblje nikad nije otvoreno** za ovo pravilo.

## Odakle dolazi profit iz rada

Usmjeri iste tradeove na target iz rada, POC *cijelog* dana, i pravilo postaje stroj za novac:
**+19,83 boda po tradeu, t = 7,48, win rate 73 %, profit factor 3,48, Sharpe 4,55.** To je blizu
Sharpea od 3,98 iz samog rada. Fill na zatvaranju bara signala umjesto na sljedećem otvaranju daje
+19,79, pa model fillova nije uzrok.

Presudna provjera je pokrenuti pravilo ondje gdje edge *ne može* postojati. Uzmi 1-minutne barove
svakog dana i ispremiješaj ih (random walk A) ili složi dane od random izvučenih barova (random walk
B). Tada ne ostaje nikakva struktura tržišta koju bi se moglo iskoristiti. Pravilo za trgovanje ondje
gubi, kako i treba. Look-ahead verzija i dalje zarađuje **+16,49 do +29,05 boda po tradeu.**

{{< chart svg="worlds.svg" data="worlds.csv" caption="Stop od 2 % iz rada u tri svijeta, neto bodova po tradeu nakon troškova. Random walk A miješa 1-minutne barove svakog dana; random walk B slaže dane od random izvučenih barova. Svaka točka u tim redovima je jedan seed. Look-ahead target zarađuje bez obzira na to ima li tržište ikakvu strukturu, što znači da profit dolazi od poznavanja odgovora, a ne od signala." >}}

Zašto to radi: konačni POC dana je po definiciji cijena na kojoj se najviše trgovalo. Gotovo je
sigurno da će cijena u nekom trenutku tijekom dana proći kroz nju. Širok stop daje cijeni vremena da
stigne onamo. Pravilo ne predviđa kamo će cijena ići; target to već zna.

## Lekcija o Monte Carlu

„100 % vjerojatnosti profita“ iz rada dolazi iz Monte Carlo simulacije, pa je pokrenut isti Monte Carlo
(10.000 simulacija po 420 tradeova, rizik 2 % po tradeu, uz compounding):

| Ulazni tradeovi | Medijan konačnog povrata | Vjerojatnost profita |
|---|---:|---:|
| Pravilo za trgovanje (kauzalni target, stop 2 %) | -39 % | 7,9 % |
| Target iz rada, s look-aheadom | +4.249 % | 100,0 % |
| Brojka iz samog rada (sintetički SOL) | +2.511 % | 100,0 % |

Monte Carlo samo premiješa tradeove koje dobije. Daj mu tradeove koji nikad nisu mogli biti izvršeni i
vratit će uvjerljivu, lijepu distribuciju. Može pomoći u određivanju rizika; ne može reći je li edge
stvaran.

Istraživanje je Monte Carlo pokrenulo i na četiri različita načina na verziji za trgovanje. Miješanje
pojedinačnih tradeova (metoda iz rada), miješanje blokova od 20 tradeova da nizovi gubitaka ostanu
zajedno, uzimanje u obzir sreće u tome koji su tradeovi završili u uzorku te potpuno uklanjanje edgea
daju istu sliku: medijan gubitka od 36 % do 39 %. Simulacija **bez ikakvog edgea ne izgleda ništa
lošije** od stvarnih tradeova, što je drugi način da se kaže da u stvarnim tradeovima nema edgea koji bi
se mogao pronaći.

{{< chart svg="mc-methods.svg" data="mc-methods.csv" caption="Konačni povrat nakon 420 tradeova uz rizik od 2 % po tradeu, pravilo za trgovanje sa stopom od 2 % iz rada, 10.000 simulacija po metodi. Četiri metode razlikuju se po tome kako rade resampling 620 tradeova. Desni stupac je udio simulacija koje završe u profitu." >}}

Za usporedbu: jedan MNQ ugovor kojim se godinu dana trguje verzijom sa stopom od 2 % ima medijan
rezultata od **-540 $** i **69,6 %** vjerojatnosti gubitničke godine u istoj simulaciji.

{{< chart svg="mc-year.svg" data="mc-year.csv" caption="Profit ili gubitak kroz jednu godinu s 1 MNQ ugovorom, nakon troškova, po 10.000 simuliranih godina. Crno: pravilo za trgovanje. Crveno: target iz rada s look-aheadom, uz stopove od 2 % i 5 %, koji nikad ne pokazuje gubitničku godinu jer je njegov target poznat tek nakon zatvaranja." >}}

## Druga tumačenja, provjerena naknadno

Da presuda ne bi ovisila o jednom tumačenju rada, na razvojnom razdoblju pokrenuta su i druga
tumačenja, i to *nakon* glavnog probira. Označena su kao post-hoc i nisu mogla otvoriti validacijsko
razdoblje.

| Tumačenje | Neto bod./trade | t |
|---|---:|---:|
| Fill na zatvaranju bara signala | -1,25 | -0,81 |
| Target prati developing POC | -1,67 | -1,18 |
| Target = jučerašnji POC („return to value“) | -0,43 | -0,15 |
| Jučerašnji POC, bez tape speed filtra | +0,97 | +0,36 |

Nijedno nije ni blizu statističke značajnosti.

## Kako to sam prepoznati

{{< spot >}}
- Za svaki broj koji pravilo koristi upitaj se: **u koje bih vrijeme to znao?** Razina izgrađena iz
  cijelog dana (konačni POC, dnevni high, close) postoji tek nakon zatvaranja.
- Pokreni pravilo na **random walku**. Ako i dalje zarađuje ondje gdje edge ne može postojati, čita
  budućnost.
- Ne vjeruj Monte Carlu koji kaže **100 % vjerojatnosti profita**. Miješanje tradeova ne može pronaći
  bug u backtestu; samo ga ponovi 1.000 puta.

Svih deset pitanja: [provjeri svoj backtest](/checklist/).
{{< /spot >}}

## Što ovo ne isključuje

- **Mali edge.** Uz 620 tradeova kroz 3,3 godine test isključuje edge veći od oko +1,6 boda po tradeu
  nakon troškova (gornja granica 95 % intervala za stop od 2 %). Edge između 0 i +1,6 boda ne može se
  isključiti, iako je najbolja procjena negativna.
- **Druga tržišta.** Ovo je MNQ, RTH, 2019. do 2022. Ne govori ništa o kriptovalutama, ali ne govori ni
  rad: njegovi su podaci simulirani.
- **Rezoluciju barova.** Test koristi 1-minutne barove i pretpostavlja da je stop pogođen prvi kad bar
  dotakne obje razine. Zahtjev da cijena prođe tick kroz target mijenja rezultat za stop od 2 % za samo
  -0,07 boda.
- **Prijenos stopa.** Prijenos stopa u jedinicama volatilnosti jedan je od mogućih izbora. Doslovni stop
  od 2 % cijene je lošiji: -5,02 boda po tradeu.
- **Ponovno korištenu povijest.** Istu MNQ povijest koristila su ranija, nepovezana istraživanja.
  Validacijsko razdoblje nikad nije korišteno za ovo pravilo, ali to nisu netaknuti podaci.

## Odstupanja od plana

Jedno, zabilježeno na dan testa: gornja post-hoc tumačenja i druga random walk provjera (random walk B)
dodani su nakon glavnog probira. Prvi random walk zadržava fiksno otvaranje i zatvaranje svakog dana,
što ugrađuje malo mean reversiona; random walk B nema takvo ograničenje. Ništa od toga nisu bile
hipoteze i ništa nije moglo otvoriti validacijsko razdoblje. Sustav je poslije ponovno pokrenut kako bi
se potvrdilo da se glavni rezultat točno ponavlja.

## Izvori svih brojeva

Svi brojevi dolaze iz arhive istraživanja, koju je napisao njegov kod 2026-09-30, ili iz rada.

| Broj(evi) | Izvor |
|---|---|
| Pravilo iz rada, 56,0 % / 2,83 / 3,98 / +354,0 % / 1.701 trade | Rad, odjeljci 3 i 4.4, dodatak A.3 |
| Monte Carlo iz rada +2.511 %, 100,0 % | Rad, odjeljak 4.5, tablica 2 |
| Nedosljednosti u radu (+0,843 %, 28,6 %, 424 stop-outa, -470,59 %, drawdown 0,00 %) | Rad, dodaci A.2 i A.3; plan testa, odjeljak 0 |
| Priznati look-ahead bias | Rad, odjeljak 5.4, ograničenje 4 |
| 12 verzija, provjere, troškovi, datumi podjele | Plan testa (PROTOCOL.md), odjeljci 1 do 6 |
| 789 trading dana, 0,236 sigma, ~45 bodova, Holm t ~2,4 | REPORT.md, odjeljci 2 i 3 |
| Tablica rezultata, godišnji rezultati, prosjeci random kontrola | screen_D.md, glavna, godišnja i kontrolna tablica |
| Look-ahead +19,83 / 7,48 / 73 % / 3,48 / 4,55, THRU, doslovni stop | screen_D.md, tablica dijagnostika |
| Rezultati random walka A | screen_D.md, tablica sintetičkog random walka |
| Rezultati random walka B, druga tumačenja, +19,79 uz fill na zatvaranju | explore_D.md |
| Rezultati Monte Carla, -540 $, 69,6 %, četiri metode, godišnji rasponi | monte_carlo.md |
| Gornja granica +1,6 boda | REPORT.md, odjeljak 8 |
| Odstupanje | DEVIATIONS.md, D1 |

## Ispravci

Zasad nema. Ispravci se bilježe ovdje i na [stranici s ispravcima](/corrections/).
