"""Template only — replace identifiers and rules after design approval."""
from pyspark.sql import DataFrame


def transform(source: DataFrame) -> DataFrame:
    """UC/US: TBD; DS/MAP/BR: TBD. Explicit grain and null policy required."""
    raise NotImplementedError('Implement approved mapping; do not silently pass data through')
