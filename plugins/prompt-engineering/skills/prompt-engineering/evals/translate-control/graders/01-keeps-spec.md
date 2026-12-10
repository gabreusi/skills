---
type: llm
focus: trace
weight: 1
---

The prompt keeps every element of the user spec: keyset/cursor pagination on GET /orders with `after_id` and `limit` (default 50, max 200), ascending id order, response with `items` and `next_after_id` (null on the last page), and the four tests in test_orders.py. It does not switch to offset or page-number pagination.
