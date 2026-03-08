import sqlite3
import os
import logging
from typing import Optional, List, Dict, Any


logger = logging.getLogger(__name__)


def get_db_path() -> str:
    """Get the database path (handles both relative and absolute paths)."""
    db_path = r"C:\Users\zeixi\Codigos\plate_recognition\database\vehiculos.db"
    if not os.path.isabs(db_path):
        # Try relative to src directory
        src_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(os.path.dirname(src_dir), db_path)
    return db_path


def ensure_db() -> None:
    """Ensure the SQLite database file and table exist.

    This function will create the parent directory if necessary and execute
    a ``CREATE TABLE IF NOT EXISTS`` statement for ``vehiculos``.
    It is safe to call multiple times and is automatically invoked by every
    public function in this module.
    """
    db_path = get_db_path()
    parent = os.path.dirname(db_path)
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)
    try:
        with sqlite3.connect(db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS vehiculos (
                    placa TEXT PRIMARY KEY,
                    propietario TEXT NOT NULL,
                    vehiculo TEXT NOT NULL
                )
                """
            )
            conn.commit()
    except Exception:
        logger.exception("Failed to initialize database at %s", db_path)
        raise


def buscar_placa(placa: str) -> Optional[Dict[str, Any]]:
    """Search for a plate in the database.

    Returns None if the database file or table is not present.
    """
    try:
        ensure_db()
        db_path = get_db_path()
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row  # Return rows as dictionaries
            cur = conn.cursor()
            cur.execute("SELECT * FROM vehiculos WHERE placa=?", (placa,))
            res = cur.fetchone()

        if res:
            return dict(res)
        return None
    except sqlite3.OperationalError as e:
        logger.error("Database operational error searching for plate %s: %s", placa, e)
        return None
    except Exception:
        logger.exception("Unexpected error searching for plate %s", placa)
        return None


def registrar_placa(placa: str, propietario: str, vehiculo: str) -> bool:
    """Register a new plate in the database.

    Returns False on error (for example if the DB/table doesn't exist).
    """
    try:
        ensure_db()
        db_path = get_db_path()
        with sqlite3.connect(db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO vehiculos (placa, propietario, vehiculo) VALUES (?, ?, ?)",
                (placa, propietario, vehiculo),
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        logger.warning("Plate %s already exists", placa)
        return False
    except Exception:
        logger.exception("Error registering plate %s", placa)
        return False


def eliminar_placa(placa: str) -> bool:
    """Delete a plate from the database.

    Returns False on error or if DB/table is missing.
    """
    try:
        ensure_db()
        db_path = get_db_path()
        with sqlite3.connect(db_path) as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM vehiculos WHERE placa=?", (placa,))
            conn.commit()
            deleted = cur.rowcount > 0
        return deleted
    except Exception:
        logger.exception("Error deleting plate %s", placa)
        return False


def listar_placas() -> List[Dict[str, Any]]:
    """List all plates in the database.

    Returns:
        List of dictionaries with vehicle data
    """
    try:
        ensure_db()
        db_path = get_db_path()
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("SELECT * FROM vehiculos")
            res = cur.fetchall()

        return [dict(row) for row in res]
    except Exception:
        logger.exception("Error listing plates")
        return []