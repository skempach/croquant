---
title: "Bar-resolution artifact"
summary: "A backtest on bars guesses the path price took inside each bar. With stops close to the price, the guess decides the result."
---

A 1-minute bar records four prices: open, high, low and close. It does not record the order in
which the high and the low happened, or how often price went back and forth between them. A
backtest has to assume a path, usually one clean move from open to low to high to close.

For a wide stop that assumption rarely matters. For a stop a few points from the price it decides
everything: inside one minute, index futures often wiggle further than the stop, and every wiggle
the bar hides is a stop-out the backtest never books.

**How to spot it:** results that improve the tighter the stop gets, very high win rates with tiny
losses, a drawdown that is implausibly small, and trades that last a minute or two. Re-run the
same rules on tick data, even for a few weeks. If the profit shrinks as the resolution rises, it
came from the bars.
