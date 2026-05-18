import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("mediqueue.db")
c = conn.cursor()

# Create admins table if it doesn't exist
c.execute("""
CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# Add default admin (only if it doesn't exist)
c.execute("INSERT OR IGNORE INTO admins (username, password) VALUES (?, ?)",
          ("admin", generate_password_hash("admin123")))

conn.commit()
conn.close()
print("Admin table created and default admin added.")