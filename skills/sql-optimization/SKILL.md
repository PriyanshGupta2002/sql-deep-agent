---
name: sql-optimization
description: Use this skill whenever complex SQL is required.
---

# SQL Optimization

Prefer

CTEs

Window Functions

Aggregations

EXISTS

CASE

Avoid

SELECT \*

Cartesian products

Repeated subqueries

Multiple SQL queries when one query is sufficient.

If ranking:

ROW_NUMBER()

RANK()

DENSE_RANK()

PERCENT_RANK()

If trend analysis:

LAG()

LEAD()

SUM() OVER()
