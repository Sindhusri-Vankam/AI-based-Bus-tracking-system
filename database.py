import sqlite3

def init_db():
    conn = sqlite3.connect("bus_data.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS buses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bus_number TEXT,
            latitude REAL,
            longitude REAL
        )
    """)
    conn.commit()
    conn.close()

def update_bus(bus_number, lat, lon):
    conn = sqlite3.connect("bus_data.db")
    c = conn.cursor()

    c.execute("DELETE FROM buses WHERE bus_number=?", (bus_number,))
    c.execute("INSERT INTO buses (bus_number, latitude, longitude) VALUES (?, ?, ?)",
              (bus_number, lat, lon))

    conn.commit()
    conn.close()

def get_buses():
    conn = sqlite3.connect("bus_data.db")
    c = conn.cursor()
    c.execute("SELECT * FROM buses")
    data = c.fetchall()
    conn.close()
    return data