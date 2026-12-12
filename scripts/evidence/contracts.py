"""Physical output contract for the synthetic Customer Order Analytics exercise."""
CUSTOMER = ('customer_id', 'email', 'country', 'updated_at')
ORDER = ('order_id', 'customer_id', 'amount', 'currency', 'updated_at')
SCHEMAS = {
    'bronze_customers': {k: 'string' for k in CUSTOMER},
    'bronze_orders': {k: 'string' for k in ORDER},
    'silver_orders': {'order_id': 'string', 'customer_id': 'string', 'amount': 'decimal18_2',
                      'currency': 'string', 'updated_at': 'utc_timestamp', 'country': 'string'},
    'quarantine_orders': {**{k: 'string' for k in ORDER}, 'rejection_reason': 'string'},
    'gold_revenue': {'country': 'string', 'order_count': 'int64', 'revenue_eur': 'decimal18_2'},
}
MAX_ROWS = 10000  # local synthetic exercise only
MAX_BYTES = 64 * 1024 * 1024
