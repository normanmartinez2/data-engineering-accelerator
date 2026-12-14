-- Synthetic UC-001 / BR-006: count valid, already-deduplicated customers by country.
SELECT country, COUNT(*) AS customer_count
FROM customers
GROUP BY country
