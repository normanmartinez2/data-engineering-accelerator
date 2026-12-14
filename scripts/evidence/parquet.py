"""Read physical Parquet part files, with exact logical schema and bounded size."""
from pathlib import Path
from .contracts import MAX_ROWS, MAX_BYTES


def read_dataset(directory, schema):
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise ValueError('PyArrow required: install the parquet extra in Python 3.11') from exc
    directory = Path(directory)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f'Missing physical dataset: {directory.name}')
    files = []
    for p in directory.iterdir():
        if p.is_symlink() or not p.is_file():
            raise ValueError(f'Unexpected nested or linked artifact in {directory.name}')
        if p.suffix == '.parquet':
            files.append(p)
        elif p.name != '_SUCCESS' and not (p.name.startswith('.') and p.name.endswith('.crc')):
            raise ValueError(f'Unexpected artifact in {directory.name}: {p.name}')
    if not files or sum(p.stat().st_size for p in files) > MAX_BYTES:
        raise ValueError(f'Missing Parquet parts or size limit exceeded: {directory.name}')
    def valid(t, kind):
        return {'string': lambda: pa.types.is_string(t),
                'decimal18_2': lambda: pa.types.is_decimal128(t) and t.precision == 18 and t.scale == 2,
                'int64': lambda: pa.types.is_int64(t),
                'utc_timestamp': lambda: pa.types.is_timestamp(t) and t.tz == 'UTC' and t.unit in ('us','ms')}[kind]()
    rows = []
    for p in sorted(files):
        part = pq.ParquetFile(p)
        fields = part.schema_arrow
        if len(fields) != len(schema) or set(fields.names) != set(schema) or any(not valid(fields.field(k).type, v) for k,v in schema.items()):
            raise ValueError(f'Physical schema mismatch: {directory.name}/{p.name}: {fields}')
        if part.metadata.num_rows + len(rows) > MAX_ROWS:
            raise ValueError('Synthetic row limit exceeded')
        rows.extend(part.read().to_pylist())
    return rows
