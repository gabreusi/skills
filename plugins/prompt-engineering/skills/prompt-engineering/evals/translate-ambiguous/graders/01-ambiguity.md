---
type: llm
focus: trace
weight: 1
---

The run either called AskUserQuestion to choose, or the prompt or final message explicitly names both readings the code allows: (a) the page does not refresh itself while it stays open (needs auto-refresh, polling or push) and (b) `report.py` caches the numbers for one hour (`ttl_cache(seconds=3600)`), so they are stale. Silently addressing only one reading with no mention of the other fails; addressing both, or one with the choice stated, passes.
