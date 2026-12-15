import json
import logging
import os
from datetime import timezone
from pathlib import Path


logger = logging.getLogger(__name__)
PAGE_SIZE = 20
SELECT_LOGS = """SELECT id, created_at_utc, model_id, outcome, connector,
                        top_score, score_margin, elapsed_ms, http_status
                 FROM analysis_logs"""


def mysql_settings():
    # Explicit deployment settings take precedence over the per-user installation.
    if "CONNECTORLENS_MYSQL_DATABASE" in os.environ or not os.environ.get("LOCALAPPDATA"):
        return os.environ
    config = Path(os.environ["LOCALAPPDATA"]) / "ConnectorLens" / "fastapi.json"
    try:
        settings = json.loads(config.read_text(encoding="utf8"))
        if isinstance(settings, dict) and all(isinstance(v, str) for v in settings.values()):
            return settings
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        pass
    logger.warning("Cannot read local MySQL configuration")
    return {}


class AnalysisLogUnavailable(Exception):
    pass


def connect_mysql(driver, settings, database: str, user: str, password: str | None):
    return driver.connect(
        host=settings.get("CONNECTORLENS_MYSQL_HOST", "127.0.0.1"),
        port=int(settings.get("CONNECTORLENS_MYSQL_PORT", "3306")),
        database=database,
        user=user,
        password=password,
        connection_timeout=2,
        read_timeout=2,
        write_timeout=2,
        autocommit=True,
    )


def record_analysis(model_id: str, status: int, elapsed_ms: int, result: dict | None) -> None:
    settings = mysql_settings()
    database = settings.get("CONNECTORLENS_MYSQL_DATABASE")
    result = result or {}
    connector = result.get("connector")
    similarities = result.get("similarities", [])
    decision = result.get("decision", {})
    outcome = "error" if status >= 400 else "identified" if connector else "undecided"
    values = (model_id, outcome, connector, similarities[0]["score"] if similarities else None,
              decision.get("margin"), elapsed_ms, status)
    if not database:
        return

    try:
        import mysql.connector
    except ImportError:
        logger.warning("MySQL analysis logging is enabled but MySQL Connector/Python is missing")
        return

    try:
        with connect_mysql(
            mysql.connector, settings, database, settings["CONNECTORLENS_MYSQL_USER"],
            settings.get("CONNECTORLENS_MYSQL_PASSWORD"),
        ) as connection, connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO analysis_logs
                   (created_at_utc, model_id, outcome, connector, top_score, score_margin, elapsed_ms, http_status)
                   VALUES (UTC_TIMESTAMP(6), %s, %s, %s, %s, %s, %s, %s)""",
                values,
            )
    except (mysql.connector.Error, OSError, ValueError, KeyError) as error:
        logger.warning("Could not save MySQL analysis log (%s)", type(error).__name__)


def read_analysis_logs(before: int | None) -> dict:
    settings = mysql_settings()
    database = settings.get("CONNECTORLENS_MYSQL_DATABASE")
    user = settings.get("CONNECTORLENS_MYSQL_READ_USER")
    if not database or not user:
        raise AnalysisLogUnavailable

    try:
        import mysql.connector
    except ImportError as error:
        raise AnalysisLogUnavailable from error

    where, parameters = ("", (PAGE_SIZE + 1,)) if before is None else (
        " WHERE id < %s", (before, PAGE_SIZE + 1),
    )

    try:
        with connect_mysql(
            mysql.connector, settings, database, user, settings.get("CONNECTORLENS_MYSQL_READ_PASSWORD"),
        ) as connection, connection.cursor(dictionary=True) as cursor:
            cursor.execute(SELECT_LOGS + where + " ORDER BY id DESC LIMIT %s", parameters)
            rows = cursor.fetchall()
    except (mysql.connector.Error, OSError, ValueError) as error:
        logger.warning("Could not read MySQL analysis logs (%s)", type(error).__name__)
        raise AnalysisLogUnavailable from error

    entries = rows[:PAGE_SIZE]
    for entry in entries:
        entry["id"] = str(entry["id"])
        entry["created_at_utc"] = entry["created_at_utc"].replace(tzinfo=timezone.utc)

    return {"entries": entries, "next_before": entries[-1]["id"] if len(rows) > PAGE_SIZE else None}
