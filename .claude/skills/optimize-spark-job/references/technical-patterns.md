# Evidence-led optimization

1. Capture input bytes, file count, partitions and `df.explain('formatted')`; identify scans, exchanges and join type. Record Spark/runtime and exact commit.
2. Define baseline action (e.g. actual write in isolated synthetic storage), fixed data, warmups/runs and cache policy. Do not compare lazy plan construction to executed action. Record median, variance, shuffle/spill metrics where available.
3. Try one hypothesis: filter/project early; broadcast only when measured dimension size fits; adjust partitioning based on skew/size; remove unnecessary UDF; enable AQE only with reviewed runtime support. Avoid arbitrary repartition counts or caching everything.
4. Check schema, values, duplicates, replay and reconciliation before claiming benefit. Compare the same action and data; no extrapolated cloud cost claims.

Use `src/datalake/benchmark.py` for bounded local timing and `references/practice.md` (report template). Production performance and worker sizing require authorized representative runs.
