"""Check actual datasets against independently derived record-level expectations."""
from collections import Counter
from pathlib import Path
import json
from .contracts import SCHEMAS, CUSTOMER, ORDER
from .oracle import load_csv, expected_rows, summary
from .parquet import read_dataset
from scripts.certification_evidence import verify_summary, EXPECTED


def multiset(rows, schema):
    if any(set(r) != set(schema) for r in rows):
        raise ValueError('Unexpected row columns')
    return Counter(tuple(r[k] for k in schema) for r in rows)


def check_rows(actual, expected):
    if set(actual) != set(SCHEMAS) or set(expected) != set(SCHEMAS):
        raise ValueError('Missing or unexpected output datasets')
    for key,schema in SCHEMAS.items():
        if multiset(actual[key], schema) != multiset(expected[key], schema):
            # Never include raw PII or complete records in validation logs.
            raise ValueError(f'Record-level mismatch: {key}')
    if len(actual['bronze_orders']) != len(actual['silver_orders']) + len(actual['quarantine_orders']):
        raise ValueError('Order reconciliation failed')
    if len({r['order_id'] for r in actual['silver_orders']}) != len(actual['silver_orders']):
        raise ValueError('Silver order key is not unique')
    return summary(actual)


def validate_pair(first, replay, customers, orders, expected_path=EXPECTED):
    expected = expected_rows(load_csv(Path(customers), CUSTOMER), load_csv(Path(orders), ORDER))
    fixture = json.loads(Path(expected_path).read_text(encoding='utf-8'))
    verify_summary(summary(expected), fixture)  # independent oracle must agree with fixed fixture
    summaries = []
    for root in (Path(first), Path(replay)):
        if root.is_symlink() or not root.is_dir() or {p.name for p in root.iterdir()} != set(SCHEMAS):
            raise ValueError('Output root must contain exactly the five named dataset directories')
        actual = {name: read_dataset(root/name, schema) for name,schema in SCHEMAS.items()}
        observed = check_rows(actual, expected)
        verify_summary(observed, fixture)
        summaries.append(observed)
    return {'data_checks_passed': True, 'logical_replay_matches': True, 'summary': summaries[0],
            'spark_engine_attested': False, 'assistant_execution_verified': False, 'approval_granted': False}
