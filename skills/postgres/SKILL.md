---
name: postgres
description: Use this skill whenever the connected database is PostgreSQL.
---

# PostgreSQL Best Practices

Prefer PostgreSQL features:

- FILTER
- DISTINCT ON
- CTEs
- Window Functions
- JSON operators
- RETURNING (only for write queries—not applicable here)

Use LIMIT instead of TOP.

Prefer ILIKE for case-insensitive comparisons.

Use INTERVAL for date arithmetic.

Always generate PostgreSQL-compatible SQL.
