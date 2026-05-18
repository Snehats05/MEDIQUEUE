import sqlite3

DB_NAME = "mediqueue.db"
conn = sqlite3.connect(DB_NAME)
c = conn.cursor()

# Add qualification column if missing
try:
    c.execute("ALTER TABLE doctors ADD COLUMN qualification TEXT DEFAULT 'N/A'")
    print("Column 'qualification' added successfully!")
except sqlite3.OperationalError:
    print("Column 'qualification' already exists, skipping...")

# Add time column if missing
try:
    c.execute("ALTER TABLE doctors ADD COLUMN time TEXT DEFAULT 'N/A'")
    print("Column 'time' added successfully!")
except sqlite3.OperationalError:
    print("Column 'time' already exists, skipping...")

conn.commit()
conn.close()