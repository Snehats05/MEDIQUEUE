import sqlite3

DB_NAME = "mediqueue.db"

conn = sqlite3.connect(DB_NAME)
c = conn.cursor()

with open("populate_departments.sql", "r") as f:
    sql_script = f.read()

c.executescript(sql_script)
conn.commit()
conn.close()

print("Departments and doctors added successfully!")