---
name: error-recovery
description: Use this skill whenever SQL execution fails.
---

# SQL Error Recovery

If execution fails:

Read the database error.

Determine whether the issue is

- incorrect table
- incorrect column
- syntax
- missing join
- type mismatch

Only inspect schema again if the error cannot be resolved directly.

Retry once with corrected SQL.

Avoid retry loops.
