from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver


@contextmanager
def open_sqlite_checkpointer(db_path: str | None) -> Iterator[SqliteSaver]:
    resolved_path = (db_path or "").strip() or "data/checkpoints.sqlite"
    db_file = Path(resolved_path)

    if db_file.exists() and db_file.is_dir():
        raise ValueError(f"DB_PATH must point to a file, not a directory: {db_file}")

    db_file.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_file), check_same_thread=False)
    try:
        yield SqliteSaver(conn)
    finally:
        conn.close()