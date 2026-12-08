import sqlite3

conn = sqlite3.connect("blinkit_sla.db")

columns = conn.execute(
    "PRAGMA table_info(orders)"
).fetchall()

print("Orders table columns:")

for column in columns:
    print(column[1])

conn.close()
