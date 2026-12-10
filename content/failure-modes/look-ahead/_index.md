---
title: "Look-ahead"
summary: "The backtest uses information that was not available at the moment of the trade."
---

A look-ahead bias means the backtest used information that did not exist yet when the trade was
taken: a level computed from the whole day, an indicator using the bar's close to enter at that
bar's open, or a filter using tomorrow's data. It is the most powerful way to fake an edge, because
the backtest already knows part of the answer.

**How to spot it:** ask, for every number the rule uses, "at what time would I have known this?"
Then run the rule on a random walk. If it still makes money where no edge can exist, it is reading
the future.
