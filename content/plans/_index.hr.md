---
title: "Planovi testova, objavljeni prije testa"
summary: "Svako novo istraživanje počinje ovdje: točna pravila, podaci, verzije i prag za prolaz, objavljeni prije nego što postoji ijedan rezultat."
---

Backtest se može naknadno podešavati dok ne izgleda dobro. Obrana je prvo fiksirati pravila i tu
obvezu učiniti provjerljivom. Od sada svako istraživanje ide ovako:

1. **Plan se napiše** i objavi ovdje: tvrdnja i njezin izvor, podaci, podjela na godine korištene za
   izradu testa i godine koje ostaju zapečaćene, svaka verzija koja će se isprobati, troškovi, random
   usporedbe i prag koji verzija mora prijeći da bi prošla.
2. **Plan se sprema (commit) u javni repozitorij stranice** prije nego što se test pokrene. Svaka
   stranica plana vodi na cijelu povijest svoje datoteke, pa je svaka kasnija izmjena vidljiva s
   datumom.
3. **Snimka odlazi na Internet Archive.** Datum commita može postaviti onaj tko ga radi; datum
   Archivea ne može. Snimka je povezana s plana.
4. **Zatim se pokreće test,** a slučaj vodi natrag na plan. Svaka promjena nakon te točke je zabilježeno
   odstupanje, navedeno u slučaju s razlogom.

Slučajevi napisani prije pokretanja ove stranice imali su planove koji su čuvani privatno; to piše
na njihovom vrhu. Vidi [preregistraciju](/methodology/#preregistration) za objašnjenje zašto je to
važno.
