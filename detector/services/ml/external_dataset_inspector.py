import sqlite3
from contextlib import closing
from pathlib import Path


def inspect_external_db(db_path: str) -> dict:
    path = Path(db_path)
    tables = []
    for table_name in list_tables(db_path):
        tables.append(
            {
                "name": table_name,
                "row_count": count_rows(db_path, table_name),
                "columns": get_table_schema(db_path, table_name),
                "preview": preview_table(db_path, table_name),
            }
        )
    return {
        "database": path.name,
        "note": "External source file only. Main project database is PostgreSQL.",
        "tables": tables,
    }


def list_tables(db_path: str) -> list[str]:
    with closing(_connect_readonly(db_path)) as connection:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
    return [row[0] for row in rows]


def get_table_schema(db_path: str, table_name: str) -> list[dict]:
    _validate_table_name(db_path, table_name)
    with closing(_connect_readonly(db_path)) as connection:
        rows = connection.execute(f'PRAGMA table_info("{table_name}")').fetchall()
    return [{"name": row[1], "type": row[2]} for row in rows]


def preview_table(db_path: str, table_name: str, limit: int = 5) -> list[dict]:
    _validate_table_name(db_path, table_name)
    with closing(_connect_readonly(db_path)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(f'SELECT * FROM "{table_name}" LIMIT ?', (limit,)).fetchall()
    return [dict(row) for row in rows]


def count_rows(db_path: str, table_name: str) -> int:
    _validate_table_name(db_path, table_name)
    with closing(_connect_readonly(db_path)) as connection:
        row = connection.execute(f'SELECT COUNT(*) FROM "{table_name}"').fetchone()
    return int(row[0])


def _connect_readonly(db_path: str) -> sqlite3.Connection:
    path = Path(db_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset file not found. Place DS.db, SS.db and TS.db inside data/near_duplicate_dataset/: {db_path}"
        )
    uri = f"{path.resolve().as_uri()}?mode=ro"
    return sqlite3.connect(uri, uri=True)


def _validate_table_name(db_path: str, table_name: str) -> None:
    if table_name not in list_tables(db_path):
        raise ValueError(f"Table {table_name!r} was not found in external dataset {db_path!r}.")
