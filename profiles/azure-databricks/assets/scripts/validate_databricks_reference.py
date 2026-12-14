"""Read-only independent QA of actual Unity Catalog Delta tables; no approval or deployment.
Run from separately authorized QA compute with repo available, not as the candidate job.
"""
import argparse
import json
from datetime import timezone
from pathlib import Path
from scripts.evidence.contracts import SCHEMAS, CUSTOMER, ORDER, MAX_ROWS
from scripts.evidence.oracle import expected_rows, load_csv, summary
from scripts.evidence.validator import check_rows
from scripts.certification_evidence import EXPECTED, verify_summary
from platform_runtime.databricks_job import table, validate_catalog

ROOT = Path(__file__).resolve().parents[1]


def validate_tables(spark, catalog):
    validate_catalog(catalog)
    spark.conf.set('spark.sql.session.timeZone', 'UTC')
    expected = expected_rows(load_csv(ROOT/'data/samples/customers.csv', CUSTOMER),
                             load_csv(ROOT/'data/samples/claude-certification/orders.csv', ORDER))
    fixed = json.loads(EXPECTED.read_text(encoding='utf-8'))
    verify_summary(summary(expected), fixed)
    actual = {}
    versions = {}
    types = {'string': 'string', 'decimal18_2': 'decimal(18,2)', 'utc_timestamp': 'timestamp', 'int64': 'bigint'}
    for name, contract in SCHEMAS.items():
        target = table(catalog, name)
        detail = spark.sql(f'DESCRIBE DETAIL {target}').first()
        if detail['format'] != 'delta':
            raise ValueError(f'Not a Delta table: {name}')
        # Pin the current table version; QA must run while the reference job is idle.
        version = int(spark.sql(f'DESCRIBE HISTORY {target} LIMIT 1').first()['version'])
        versions[name] = version
        df = spark.sql(f'SELECT * FROM {target} VERSION AS OF {version}')
        if len(df.schema.fields) != len(contract) or {f.name: f.dataType.simpleString() for f in df.schema} != {k: types[v] for k,v in contract.items()}:
            raise ValueError(f'Schema mismatch: {name}')
        # TimestampType collect uses driver timezone for naive timestamps. Serialize in Spark UTC first.
        from pyspark.sql import functions as F
        for k,v in contract.items():
            if v == 'utc_timestamp':
                df = df.withColumn(k, F.date_format(k, "yyyy-MM-dd'T'HH:mm:ss.SSSSSS'Z'"))
        records = [r.asDict() for r in df.limit(MAX_ROWS+1).collect()]
        if len(records) > MAX_ROWS:
            raise ValueError('Synthetic row bound exceeded')
        from datetime import datetime
        for row in records:
            for k,v in contract.items():
                if v == 'utc_timestamp' and row[k] is not None:
                    row[k] = datetime.fromisoformat(row[k].replace('Z', '+00:00')).astimezone(timezone.utc)
        actual[name] = records
    observed = check_rows(actual, expected)
    verify_summary(observed, fixed)
    return {'data_checks_passed': True, 'summary': observed, 'delta_versions': versions, 'catalog': catalog, 'approval_granted': False,
            'note': 'Read-only data check, not execution attestation or replay certification.'}


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--catalog', required=True); p.add_argument('--output', required=True)
    a = p.parse_args(); validate_catalog(a.catalog)
    from pyspark.sql import SparkSession
    result = validate_tables(SparkSession.builder.getOrCreate(), a.catalog)
    with open(a.output, 'x', encoding='utf-8') as f: json.dump(result, f, indent=2); f.write('\n')
    print('Independent reference data checks passed; no gate approved.')


if __name__ == '__main__': main()
