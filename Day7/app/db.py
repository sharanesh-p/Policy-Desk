"""SQLite database connections, explicit transactions, and repeatable migrations."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

MIGRATIONS = Path(__file__).parent / "migrations"


class Database:
    """Thin SQLite wrapper providing transactional sessions and schema migrations."""

    def __init__(self, path: str):
        self.path = path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, check_same_thread=False, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 10000")
        if self.path != ":memory:":
            conn.execute("PRAGMA journal_mode = WAL")
        return conn

    @contextmanager
    def session(self, write: bool = False) -> Iterator[sqlite3.Connection]:
        """Commit if the block succeeds, roll back if it raises."""
        conn = self._connect()
        try:
            # IMMEDIATE takes the write lock upfront so two writers cannot deadlock.
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def migrate(self) -> list[str]:
        """Apply any pending SQL migration files once, returning applied filenames."""
        applied_now: list[str] = []
        with self.session(write=True) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS schema_version (name TEXT PRIMARY KEY)")
            seen = {row["name"] for row in conn.execute("SELECT name FROM schema_version")}
            for path in sorted(MIGRATIONS.glob("*.sql")):
                if path.name in seen:
                    continue
                sql = path.read_text(encoding="utf-8")
                for statement in sql.split(";"):
                    if statement.strip():
                        conn.execute(statement)
                conn.execute("INSERT INTO schema_version VALUES (?)", (path.name,))
                applied_now.append(path.name)
        return applied_now
