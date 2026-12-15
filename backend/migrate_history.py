"""Copy the previous SQLite history without overwriting conflicting MySQL records."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

COLUMNS = "id, created_at_utc, model_id, outcome, connector, top_score, score_margin, elapsed_ms, http_status"


def migrate(connection, source: Path):
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise ValueError("SQLite integrity check failed")
        rows = db.execute(f"SELECT {COLUMNS} FROM analysis_logs ORDER BY id").fetchall()

    inserted = 0
    connection.start_transaction()
    try:
        with connection.cursor() as cursor:
            lookup = f"SELECT {COLUMNS} FROM analysis_logs WHERE id=%s"
            for row in rows:
                stamp = datetime.fromisoformat(row[1])
                if stamp.tzinfo is not None:
                    stamp = stamp.astimezone(timezone.utc).replace(tzinfo=None)
                expected = (row[0], stamp, *row[2:])
                cursor.execute(lookup, (row[0],))
                if cursor.fetchone() is None:
                    cursor.execute(f"INSERT INTO analysis_logs ({COLUMNS}) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", expected)
                    inserted += 1
                cursor.execute(lookup, (row[0],))
                if cursor.fetchone() != expected:
                    raise ValueError(f"History conflict at id {row[0]}")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    return {"source": len(rows), "inserted": inserted, "verified": len(rows)}
