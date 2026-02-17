import sqlite3

DB_FILE = "healthvault.db"


def get_db():
    """Open a connection to the SQLite database file.
    check_same_thread=False is needed because FastAPI can handle
    requests on different threads."""
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)

    # This makes rows behave like dictionaries (row["name"])
    # instead of plain tuples (row[0])
    conn.row_factory = sqlite3.Row

    return conn


def init_db():
    """Create all tables if they don't already exist.
    Called once when the server starts."""
    conn = get_db()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS profile (
            id          INTEGER PRIMARY KEY,
            name        TEXT,
            dob         TEXT,
            blood_type  TEXT,
            insurance   TEXT,
            ec_name     TEXT,
            ec_phone    TEXT
        );

        CREATE TABLE IF NOT EXISTS appointments (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            title     TEXT,
            doctor    TEXT,
            specialty TEXT,
            date      TEXT,
            time      TEXT
        );

        CREATE TABLE IF NOT EXISTS conditions (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT,
            diagnosed  TEXT,
            status     TEXT
        );

        CREATE TABLE IF NOT EXISTS medications (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            name    TEXT,
            detail  TEXT,
            status  TEXT
        );
    """)

    # Seed a blank profile row if none exists yet.
    # The profile table always has exactly one row (id = 1).
    existing = conn.execute("SELECT id FROM profile WHERE id = 1").fetchone()
    if not existing:
        conn.execute(
            "INSERT INTO profile (id, name) VALUES (1, 'Your Name')"
        )

    conn.commit()
    conn.close()
