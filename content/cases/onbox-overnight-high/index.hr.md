---
title: "Overnight high bude dotaknut u 79 % sesija. Kao i svaka razina jednako blizu."
date: 2026-12-09
tested: 2026-11-07
slug: onbox-overnight-high
claim: "Kad se RTH sesija otvori u gornjoj polovini overnight boxa, cijena dotakne overnight high u oko 80 % slučajeva (a overnight low kad se otvori u donjoj polovini)."
verdict: NO-EDGE
verdict_line: "Tih 80 % je stvarno: 79,4 % na MNQ-u. Random razina na istoj udaljenosti od otvaranja bude pogođena u 79,0 % slučajeva, pa overnight high ne dodaje ništa."
summary: "Tvrdnja da overnight high bude dotaknut u oko 80 % slučajeva potvrđuje se na MNQ-u (79,4 %). No random razina na istoj udaljenosti bude pogođena u 79,0 % slučajeva. Sama razina ne nosi nikakvu informaciju; sav posao obavlja njezina udaljenost od otvaranja."
market: "MNQ futures"
data: "MNQ 1-minutni barovi. In-sample 2019-10-03 do 2024-08-15 (1.104 sesije). Out-of-sample 2024-08-16 do 2026-09-11 (474 sesije) ostao je zapečaćen."
source:
  name: "Moja vlastita ideja, zapisana kao plan testa prije nego što sam njome trgovao"
  url: ""
  note: ""
preregistration:
  status: internal
  date: 2026-11-07
  note: "Glavne mjere i prag za prolaz zadani su u planu istraživanja prije pokretanja"
trials: "2 glavne mjere zadane unaprijed, plus 44 opisna retka po podskupinama koji nisu bili hipoteze"
failure-modes: ["base-rate"]
code: "Još nije objavljen."
toc: true
ticker: "Overnight high 80 %"
readout:
  value: "+0,7 p. b."
  label: "edgea nad random razinom na istoj udaljenosti; trebalo je +5 p. b."
figures:
  - label: "Tvrdnja"
    value: "oko 80 %"
    note: "overnight high (ili low) dotaknut tijekom sesije"
  - label: "Izmjereno na MNQ-u"
    value: "79,4 %"
    note: "od 1.102 sesije: sama tvrdnja se potvrđuje"
  - label: "Random razina, ista udaljenost"
    value: "79,0 %"
    note: "usporedivi baseline, izgrađen iz cjenovnih putanja drugih sesija"
  - label: "Pogođen prvi, prije suprotne razine"
    value: "73,5 % prema 72,8 %"
    note: "izmjereno prema random razini: mjera koja je bitna za trade"
---

Ovo je moja vlastita ideja, i pala je. Bio sam siguran da RTH sesija „ode po“ overnight high; gledao
sam to na grafovima iznova i iznova. Test mi je dao za pravo: događa se u 79,4 % slučajeva. A onda je
pokazao da random razina na istoj udaljenosti bude pogođena u 79,0 % slučajeva. Razina nije bila
magnet. Samo je bila blizu. U nastavku: kako istinit broj i dalje može vrijediti nula i jedno pitanje
koje bi mi uštedjelo cijeli test.

## Tvrdnja i odakle dolazi

Overnight sesija (od 18:00 do 09:29 ET) ostavlja high i low: **overnight box**. Mnogi intraday traderi
prate te razine. Moja je ideja bila da RTH sesija obično „ode po“ jednu od njih, i prije nego što sam
njome trgovao, zapisao sam je kao konkretnu tvrdnju koja se može testirati:

- Ako je otvaranje u 09:30 u **gornjoj polovini** overnight boxa, cijena do zatvaranja dotakne
  **overnight high** u oko 80 % slučajeva.
- Ako je otvaranje u **donjoj polovini**, jednako često dotakne **overnight low**.

Brojka od 80 % bila je moja vlastita procjena iz gledanja grafova. Testirati vlastite ideje istim
provjerama kao i tuđe upravo je smisao ove stranice.

## Što je testirano

- **Tržište:** MNQ (Micro E-mini Nasdaq-100 futures), 1-minutni barovi.
- **Overnight box:** high i low od 18:00 prethodne večeri do 09:29 ET.
- **Položaj otvaranja:** gdje se otvaranje u 09:30 nalazi unutar boxa, od 0 (na lowu) do 1 (na highu).
  0,5 i više računa se kao gornja polovina.
- **Dodir:** high RTH sesije dosegne overnight high (ili low dosegne overnight low) u bilo kojem
  trenutku do zatvaranja. Je li target dosegnut **prije** suprotne razine mjereno je zasebno, jer to je
  ono što je bitno za trade.
- **Sesije:** samo trading dani na NYSE-u. Expiry tjedni su izbačeni, da nijedna sesija ne miješa dva
  ugovora; izbačeni su i dani s ranijim zatvaranjem i dani s rupama u podacima. Ostalo je 1.578 sesija.
  Korišteno je prvih 70 % po datumu, 1.104 sesije od listopada 2019. do kolovoza 2024.; zadnjih 30 %
  ostaje zapečaćeno.

Ovo je bio **opisni** test same tvrdnje. Nije pokrenuto nikakvo trading pravilo i nije računat P&L,
jer trade na temelju tvrdnje ima smisla samo ako razina prolazi bolje od slučaja.

## Provjera: pobijediti random razinu na istoj udaljenosti

Hit rate sam po sebi malo znači. Razina 20 bodova iznad otvaranja dosegne se većinu dana, bila ona
overnight high ili ne. Zato je target svake sesije uspoređen s **usporedivom random razinom**:

1. Izmjeri udaljenost sesije od otvaranja do njezina targeta, u jedinicama prosječnog dnevnog rangea
   tog dana (ATR kroz 14 dana).
2. Postavi tu istu udaljenost, u istom smjeru, na cjenovnu putanju svake *druge* sesije od njezina
   otvaranja.
3. Udio tih sesija koje je dosegnu je baseline: koliko često razina toliko udaljena bude pogođena u
   svakom slučaju.

Uzlazni trend Nasdaqa ugrađen je u baseline, jer se targeti prema gore testiraju na kretanjima prema
gore.

| Provjera | Pravilo | Zašto ovako strogo |
|---|---|---|
| Zadano unaprijed | Glavna mjera: target pogođen prije suprotne razine, prema usporedivom baselineu; druga mjera: target uopće dotaknut | Izbor mjere nakon gledanja podataka učini da gotovo sve izgleda dobro. |
| Značajan edge | Barem +5 postotnih bodova iznad baselinea, uz p &lt; 0,05 | Prag je postavljen prije pokretanja, pa se mala razlika pronađena naknadno ne može napuhati u edge. |
| Nesigurnost | 95 % intervali iz block bootstrapa (blokovi od 20 sesija, 2.000 izvlačenja) | Dani na tržištu nisu neovisni; blokovi čuvaju tu strukturu. |
| Zapečaćeni podaci | Zadnje 474 sesije ostaju neotvorene osim ako tvrdnja prođe | One su test za svako trading pravilo izgrađeno kasnije. |

## Rezultati

**Tvrdnja je istinita i ne znači ništa.** Overnight razina bude dotaknuta u 79,4 % slučajeva, ali
random razina na istoj udaljenosti bude dotaknuta u 79,0 % slučajeva.

{{< chart svg="observed-vs-baseline.svg" data="observed-vs-baseline.csv" caption="Izmjereni hit rate (pune točke) prema usporedivoj random razini (prazne točke), in-sample sesije 2019-10 do 2024-08. Oznaka u svakom retku je razlika u postotnim bodovima. Nijedan redak nije ni blizu praga od +5 bodova." >}}

| Mjera | Sesije | Izmjereno | Random razina | Razlika (95 % interval) | p |
|---|---:|---:|---:|---:|---:|
| Target dotaknut do zatvaranja | 1.102 | 79,4 % | 79,0 % | +0,4 p. b. (-1,7 do +2,0) | 0,41 |
| **Target pogođen prije suprotne razine (glavna)** | 1.102 | **73,5 %** | **72,8 %** | **+0,7 p. b. (-1,4 do +2,5)** | 0,30 |
| Gornja polovina: overnight high dotaknut | 609 | 83,1 % | 81,8 % | +1,3 p. b. (-0,9 do +3,1) | 0,14 |
| Donja polovina: overnight low dotaknut | 493 | 74,8 % | 75,6 % | -0,8 p. b. (-3,9 do +2,0) | 0,72 |

Što još podaci kažu:

- **Oblik „magneta“ samo je udaljenost.** Podijeljeno po tome gdje se sesija otvara unutar boxa,
  vjerojatnost dodira svake razine prati liniju random razine u svakoj desetini boxa, jednako za high i
  za low.
- **Ništa bolje od random walka.** Za pogađanje targeta prvog, random walk bez trenda postigao bi
  76,2 % s istih početnih položaja. Izmjerenih 73,5 % je malo *ispod* toga.
- **Isti timing kao slučaj.** Medijan vremena do dodira je 6 minuta, i izmjereno i u baselineu. Čekanje
  do 09:45, 10:00, 10:30 ili 11:00 ne mijenja sliku: kasniji hit rateovi odgovaraju baselineu unutar
  2,5 boda.
- **Gornja polovina pobjeđuje donju samo zato što Nasdaq dugoročno raste,** a baseline već sadrži taj trend.

{{< chart svg="by-open-position.svg" data="by-open-position.csv" caption="Vjerojatnost dodira overnight higha (lijevo) i lowa (desno) po tome gdje se otvaranje u 09:30 nalazi unutar boxa, izmjereno (puna linija) prema usporedivoj random razini (isprekidana). Što je otvaranje bliže razini, to je češće dotaknuta, točno kako predviđa sama udaljenost." >}}

{{< chart svg="decay.svg" data="decay.csv" caption="Ako razina nije dotaknuta do određenog vremena, vjerojatnost da će biti dotaknuta kasnije u istoj sesiji, izmjereno (puna linija) prema usporedivoj random razini (isprekidana). Okomite linije su 95 % intervali iz bootstrapa istraživanja. Dvije krivulje padaju zajedno, pa čekanje na kasniji ulaz ne dodaje ništa." >}}

## Zašto nije prošlo

Pravilo koje dijeli box na pola stavlja target **blizu otvaranja**. Razina toliko blizu dosegne se
većinu dana, što god ona bila. Tih 80 % dolazi od te udaljenosti, a ne od ičega posebnog u overnight
highu ili lowu. To je [iluzija base ratea](/failure-modes/base-rate/): istinit broj koji zvuči kao edge
dok se ne upita koliko bi dao sam slučaj.

Pojavio se jedan stvaran učinak, ali tiče se volatilnosti, a ne smjera. Sesije u kojima **nijedna**
razina nije dotaknuta rjeđe su nego u baselineu (3,8 % prema 6,1 %). Širok overnight box obično
prethodi živahnom danu, pa RTH sesija dosegne barem jedan rub boxa češće nego što predviđa njezin
prosječni range. To ne govori ništa o tome *koji* rub, pa nije od koristi za trade u određenom smjeru.

## Podskupine i zašto se ne računaju

Izvještaj je rezultate razložio na 44 načina: po danu u tjednu, širini boxa, gapu, danima s vijestima
i položaju. Nekoliko redaka doseže p &lt; 0,05, na primjer dani FOMC-a (+9,6 bodova na samo 30
sesija), gap od targeta (+5,3) i petci (-5,6). Uz 44 retka, otprilike dva bi prešla tu granicu samo
slučajno, a nijedan nije izabran unaprijed. Čitati ih kao nalaze bila bi upravo greška [multiple
testinga](/methodology/#multiple-testing) koju ova stranica postoji da izbjegne.

Graf prikazuje 22 retka za glavnu mjeru, svaki s 95 % intervalom iz bootstrapa istraživanja: 2.000
bootstrap uzoraka sastavljenih od cijelih blokova od 20 sesija, Monte Carlo koji pokazuje koliko bi se
svaki broj mogao pomaknuti samo zbog sreće. Samo jedan interval ostaje iznad nule, otprilike koliko
slučaj predviđa za 22 retka, i nijedan ne doseže +5 bodova koje je plan tražio.

{{< chart svg="subgroups.svg" data="subgroups.csv" caption="Edge nad usporedivom random razinom za glavnu mjeru (target pogođen prije suprotne razine), sve sesije i 22 podskupine, s 95 % bootstrap intervalima (blokovi od 20 sesija, 2.000 izvlačenja). Isprekidana linija je +5 bodova zadanih kao značajno. Crveno je označen jedini interval koji ostaje iznad nule: gap od targeta, +6,6 bodova na 212 sesija, nije izabran unaprijed." >}}

## Kako to sam prepoznati

{{< spot >}}
- Nikad ne prihvaćaj hit rate sam za sebe. Upitaj: **koliko bi često bila pogođena random razina na
  istoj udaljenosti?** To je broj koji treba pobijediti.
- Što je target bliže ulazu, to mu je hit rate viši, kako god se razina zvala.
- Edge je **razlika** od tog baselinea, a ne hit rate. Ovdje je bio +0,7 postotnih bodova, a plan je
  tražio +5.

Svih deset pitanja: [provjeri svoj backtest](/checklist/).
{{< /spot >}}

## Što ovo ne isključuje

- **Mali edge.** 95 % interval za glavnu mjeru doseže +2,5 boda. Edge od 1 ili 2 boda ne može se
  isključiti, ali je daleko ispod +5 bodova zadanih kao značajno.
- **Trading pravila koja razinu koriste drukčije.** Ovo testira tvrdnju o dodiru, a ne svaku strategiju
  koja spominje overnight high, poput fadea ili breakouta kroz njega.
- **Otvaranja izvan boxa.** Budući da box traje do 09:29, otvaranje u 09:30 gotovo je uvijek unutar
  njega (samo 2 in-sample sesije otvorile su se iznad njega). Taj dio ideje nije se mogao testirati.
- **Druga razdoblja.** Zapečaćene sesije od kolovoza 2024. do rujna 2026. nikad nisu otvorene, pa
  rezultat pokriva samo razdoblje 2019. do 2024. na MNQ-u.

## Odstupanja od plana

Jedno. Prvo pokretanje imalo je grešku u baselineu za uvjetni timing (mogao je prijeći 100 %) i
pokrenuto je prije nego što je postojao kalendar vijesti. Oboje je ispravljeno i istraživanje je
pokrenuto ponovno. Glavni brojevi identični su u oba pokretanja; ova stranica prikazuje drugo.

## Izvori svih brojeva

Svi brojevi dolaze iz izvještaja Faze 0 i Faze 1 istraživanja, koje je napisao njegov kod 2026-11-07.

| Broj(evi) | Izvor |
|---|---|
| 1.578 prihvatljivih sesija, 142 izbačena expiry tjedna, rasponi datuma in-sample i zapečaćenog dijela, 1.104 i 474 sesije | phase0.md, odjeljci Sessions i split |
| Overnight prozor, položaj otvaranja, podjela na gornju i donju polovinu, definicija dodira | phase0.md; kod istraživanja levels.py |
| 79,4 %, 79,0 %, 73,5 %, 72,8 %, gornja 83,1 % prema 81,8 %, donja 74,8 % prema 75,6 %, intervali i p-vrijednosti | phase1.md, tablice odjeljka 1-3 (null usklađen po ATR-u) |
| Provjere: glavna mjera, +5 p. b. i p &lt; 0,05, postavke bootstrapa | phase1.md, bilješke o metodi |
| 76,2 % prvog dodira za random walk | phase1.md, nakon tablica usklađenih po bodovima |
| Medijan 6 minuta, uvjetni timing unutar 2,5 boda, dotaknuto do 10:00 i 11:00 | phase1.md, odjeljci 5 i 6 i njihovo tumačenje |
| Nijedna razina dotaknuta 3,8 % prema 6,1 % | phase1.md, zbirna tablica |
| Hit rate po položaju otvaranja | phase1.md, odjeljak 4 |
| 44 retka po podskupinama, FOMC +9,6 (n 30), gap od targeta +5,3, petak -5,6 | phase1.md, odjeljci 4b i 4c i njihovo tumačenje |
| Graf podskupina: 22 retka glavne mjere, intervali, gap od targeta +6,6 (n 212) | phase1.md, odjeljak 4c |
| Vjerojatnost kasnijeg dodira po vremenu, intervali | phase1.md, odjeljak 6 |
| 2 sesije otvorene iznad boxa | phase1.md, odjeljak ABOVE/BELOW |
| Odstupanje (greška u 1. pokretanju) | phase1.md, bilješka u evidenciji |

## Ispravci

Zasad nema. Ispravci se bilježe ovdje i na [stranici s ispravcima](/corrections/).
