---
title: "Artefakt rezolucije barova"
summary: "Backtest na barovima nagađa putanju cijene unutar svakog bara. Kad su stopovi blizu cijene, to nagađanje odlučuje rezultat."
---

1-minutni bar bilježi četiri cijene: open, high, low i close. Ne bilježi redoslijed kojim su se
dogodili high i low ni koliko je puta cijena išla amo-tamo između njih. Backtest mora pretpostaviti
putanju, obično jedan čist pokret od opena preko lowa i higha do closea.

Za širok stop ta pretpostavka rijetko je bitna. Za stop nekoliko bodova od cijene odlučuje sve: unutar
jedne minute index futuresi često se zanjišu dalje od stopa, a svako njihanje koje bar sakrije je
stop-out koji backtest nikad ne proknjiži.

**Kako ga prepoznati:** rezultati koji se poboljšavaju što je stop uži, vrlo visok win rate uz sitne
gubitke, nevjerojatno malen drawdown i tradeovi koji traju minutu ili dvije. Ponovno pokreni ista
pravila na tick podacima, makar i za nekoliko tjedana. Ako se profit smanjuje kako rezolucija raste,
došao je iz barova.
