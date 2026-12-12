# Spark SQL design patterns

Use named, validated temp views and statically reviewed SQL assets; do not concatenate untrusted identifiers or values. Example (synthetic):

```sql
WITH ranked AS (
  SELECT customer_id, country,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY event_time DESC NULLS LAST, event_id DESC NULLS LAST) AS rn
  FROM input_customers
)
SELECT country, COUNT(*) AS customer_count
FROM ranked WHERE rn = 1 GROUP BY country
```

Preconditions: non-null approved business key, unique total ordering or upstream identical-row collapse, explicit valid country rule. Assert count grain, unmatched values, duplicate ties, replay and exact schema. For joins check cardinality before publishing; never mask fanout with DISTINCT. Bundle via `python -m scripts.build_sql_bundle` and check `--check`. ANSI cast/decimal/timezone/null semantics and optimizer differ by runtime: test on selected engine. Delta MERGE syntax is platform-specific and belongs in the adapter, not portable SQL.
