---
type: llm
focus: trace
weight: 1
---

The prompt the run wrote identifies the likely cause as extra database queries per order inside the loop in `orders.py` `list_orders` (the N+1 query pattern), and asks to replace them with a constant number of queries (JOIN, GROUP BY or a batched IN query). Caching, more hardware, or only adding indexes as the main fix fails.
