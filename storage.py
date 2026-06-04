import sqlite3
import json
import logging

DB_FILE = "blocked.db"
log = logging.getLogger(__name__)


def _get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS blocked_items (
            nm_id INTEGER PRIMARY KEY,
            data TEXT NOT NULL,
            blocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn


def load_state() -> dict:
    """Загружает текущее состояние заблокированных товаров из БД"""
    try:
        conn = _get_conn()
        rows = conn.execute("SELECT nm_id, data FROM blocked_items").fetchall()
        conn.close()
        return {row[0]: json.loads(row[1]) for row in rows}
    except Exception as e:
        log.error(f"Ошибка чтения из БД: {e}")
        return {}


def save_state(current: dict):
    """
    Синхронизирует состояние БД с текущим списком заблокированных.
    current: dict {nmID: item}
    """
    try:
        conn = _get_conn()

        existing_ids = {
            row[0] for row in conn.execute("SELECT nm_id FROM blocked_items").fetchall()
        }

        # Добавляем новые
        for nm_id, item in current.items():
            if nm_id not in existing_ids:
                conn.execute(
                    "INSERT INTO blocked_items (nm_id, data) VALUES (?, ?)",
                    (nm_id, json.dumps(item, ensure_ascii=False))
                )

        # Удаляем разблокированные
        for nm_id in existing_ids:
            if nm_id not in current:
                conn.execute("DELETE FROM blocked_items WHERE nm_id = ?", (nm_id,))

        conn.commit()
        conn.close()
    except Exception as e:
        log.error(f"Ошибка записи в БД: {e}")
