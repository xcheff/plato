import sqlite3

def buscar_placa(placa):
    conn = sqlite3.connect("vehiculos.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM vehiculos WHERE placa=?", (placa,))
    res = cur.fetchone()

    conn.close()
    return res