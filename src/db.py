import sqlite3
import os
from typing import Optional, List, Dict, Any


def get_db_path() -> str:
    """Get the database path (handles both relative and absolute paths)."""
    db_path = "vehiculos.db"
    if not os.path.isabs(db_path):
        # Try relative to src directory
        src_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(os.path.dirname(src_dir), db_path)
    return db_path


def buscar_placa(placa: str) -> Optional[Dict[str, Any]]:
    """Search for a plate in the database.
    
    Args:
        placa: License plate string to search for
        
    Returns:
        Dictionary with vehicle data if found, None otherwise
    """
    try:
        db_path = get_db_path()
        if not os.path.exists(db_path):
            print(f"⚠️  Database not found: {db_path}")
            return None
            
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        cur = conn.cursor()

        cur.execute("SELECT * FROM vehiculos WHERE placa=?", (placa,))
        res = cur.fetchone()

        conn.close()
        
        if res:
            return dict(res)
        return None
    except sqlite3.OperationalError as e:
        print(f"❌ Database error: {e}")
        return None
    except Exception as e:
        print(f"❌ Error searching plate: {e}")
        return None


def registrar_placa(placa: str, propietario: str, vehiculo: str) -> bool:
    """Register a new plate in the database.
    
    Args:
        placa: License plate
        propietario: Owner name
        vehiculo: Vehicle description
        
    Returns:
        True if successful, False otherwise
    """
    try:
        db_path = get_db_path()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()

        cur.execute("INSERT INTO vehiculos (placa, propietario, vehiculo) VALUES (?, ?, ?)",
                    (placa, propietario, vehiculo))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        print(f"⚠️  Plate {placa} already exists")
        return False
    except Exception as e:
        print(f"❌ Error registering plate: {e}")
        return False


def eliminar_placa(placa: str) -> bool:
    """Delete a plate from the database.
    
    Args:
        placa: License plate to delete
        
    Returns:
        True if successful, False otherwise
    """
    try:
        db_path = get_db_path()
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()

        cur.execute("DELETE FROM vehiculos WHERE placa=?", (placa,))
        conn.commit()
        deleted = cur.rowcount > 0
        conn.close()
        return deleted
    except Exception as e:
        print(f"❌ Error deleting plate: {e}")
        return False


def listar_placas() -> List[Dict[str, Any]]:
    """List all plates in the database.
    
    Returns:
        List of dictionaries with vehicle data
    """
    try:
        db_path = get_db_path()
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("SELECT * FROM vehiculos")
        res = cur.fetchall()
        
        conn.close()
        return [dict(row) for row in res]
    except Exception as e:
        print(f"❌ Error listing plates: {e}")
        return []