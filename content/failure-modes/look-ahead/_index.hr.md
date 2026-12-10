---
title: "Look-ahead bias"
summary: "Backtest koristi informacije koje nisu bile dostupne u trenutku tradea."
---

Look-ahead bias znači da je backtest koristio informacije koje još nisu postojale kad je trade otvoren:
razinu izračunatu iz cijelog dana, indikator koji koristi close bara za ulaz na openu tog istog bara ili
filtar koji koristi sutrašnje podatke. To je najjači način da se lažira edge, jer backtest već zna dio
odgovora.

**Kako ga prepoznati:** za svaki broj koji pravilo koristi upitaj se „u koje bih vrijeme to znao?“.
Zatim pokreni pravilo na random walku. Ako i dalje zarađuje ondje gdje edge ne može postojati, čita
budućnost.
