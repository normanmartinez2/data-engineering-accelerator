"""Synthetic pattern only: approved keys and total ordering required."""
from pyspark.sql import functions as F, Window


def latest_per_key(df, keys, ordering):
    """Keep latest row; quarantine/reject null keys and ambiguous ties upstream.

    ordering is a nonempty list of columns in descending priority (e.g.
    event_time then immutable event_id). A complete ordering must be unique
    per key, or identical rows must be collapsed before calling.
    """
    if not keys or not ordering or len(set(keys+ordering)) != len(keys+ordering):
        raise ValueError('Specify distinct approved keys and tie-break columns')
    if '_row_rank' in df.columns:
        raise ValueError('Reserved helper column exists')
    w = Window.partitionBy(*keys).orderBy(*(F.col(c).desc_nulls_last() for c in ordering))
    return df.withColumn('_row_rank', F.row_number().over(w)).filter(F.col('_row_rank')==1).drop('_row_rank')
