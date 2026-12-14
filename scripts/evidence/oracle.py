"""QA-only reference calculations from the authorized CSVs, independent of Spark.
Never imported by the candidate pipeline. Fixed synthetic scope, not a production ETL.
"""
import csv
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from .contracts import CUSTOMER, ORDER, MAX_ROWS


def load_csv(path, fields):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError(f'Unexpected input schema: {path.name}')
        rows = []
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError('Malformed CSV row')
            rows.append({k: v if v != '' else None for k, v in row.items()})
            if len(rows) > MAX_ROWS:
                raise ValueError('Synthetic row limit exceeded')
    return rows


def timestamp(value):
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if dt.tzinfo is None:
            return None
        return dt.astimezone(timezone.utc)
    except (AttributeError, ValueError, OverflowError):
        return None


def money(value):
    if not value or not re.fullmatch(r'[+-]?\d+(?:\.\d{1,2})?', value):
        return None
    amount = Decimal(value)
    if not 0 < amount < Decimal('10000000000000000'):
        return None
    return amount.quantize(Decimal('0.01'))


def customer_index(rows):
    groups = defaultdict(list)
    for r in rows:
        key = (r['customer_id'] or '').strip()
        email = (r['email'] or '').strip().lower()
        country = (r['country'] or '').strip().upper()
        updated = timestamp(r['updated_at'])
        if key and updated and re.fullmatch(r'[A-Z]{2}', country) and re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
            groups[key].append((updated, email, country))
    result = {}
    for key, values in groups.items():
        latest = max(v[0] for v in values)
        result[key] = min((v[1], v[2]) for v in values if v[0] == latest)[1]
    return result


def expected_rows(customers, orders):
    index = customer_index(customers)
    grouped = defaultdict(list)
    quarantine, silver = [], []
    def reject(row, reason):
        quarantine.append({**row, 'rejection_reason': reason})
    for row in orders:
        key, customer = row['order_id'], row['customer_id']
        updated = timestamp(row['updated_at'])
        amount = money(row['amount'])
        reason = ('missing_id' if not key or not key.strip() or not customer or not customer.strip() else
                  'invalid_timestamp' if updated is None else
                  'invalid_currency' if row['currency'] != 'EUR' else
                  'invalid_amount' if amount is None else None)
        if reason:
            reject(row, reason)
        else:
            grouped[key].append((row, updated, amount))
    for key, values in grouped.items():
        latest = max(v[1] for v in values)
        candidates = [i for i,v in enumerate(values) if v[1] == latest]
        # Numeric amount tie-break; remaining raw fields make nonidentical rows deterministic.
        winner = min(candidates, key=lambda i: (values[i][0]['customer_id'], values[i][2], values[i][0]['currency'],
                                                tuple(values[i][0][k] or '' for k in ORDER)))
        for i, (row, updated, amount) in enumerate(values):
            if i != winner:
                reject(row, 'duplicate')
            elif row['customer_id'] not in index:
                reject(row, 'unknown_customer')
            else:
                silver.append(dict(order_id=key, customer_id=row['customer_id'], amount=amount,
                                   currency=row['currency'], updated_at=updated, country=index[row['customer_id']]))
    counts = Counter(r['country'] for r in silver)
    totals = defaultdict(lambda: Decimal('0.00'))
    for r in silver:
        totals[r['country']] += r['amount']
    gold = [dict(country=c, order_count=n, revenue_eur=totals[c]) for c,n in counts.items()]
    return {'bronze_customers': customers, 'bronze_orders': orders, 'silver_orders': silver,
            'quarantine_orders': quarantine, 'gold_revenue': gold}


def summary(rows):
    return {'input_count': len(rows['bronze_orders']), 'silver_count': len(rows['silver_orders']),
            'quarantine_count': len(rows['quarantine_orders']),
            'silver_order_ids': sorted(r['order_id'] for r in rows['silver_orders']),
            'rejects': dict(Counter(r['rejection_reason'] for r in rows['quarantine_orders'])),
            'gold': sorted([dict(country=r['country'], order_count=r['order_count'], revenue_eur=str(r['revenue_eur']))
                            for r in rows['gold_revenue']], key=lambda r:r['country'])}
