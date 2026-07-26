import sqlite3
conn = sqlite3.connect('social_agent.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM campaigns ORDER BY id DESC LIMIT 5")
print("Campaigns:")
for row in cursor.fetchall():
    print(row)

cursor.execute("SELECT * FROM images ORDER BY id DESC LIMIT 5")
print("Images:")
for row in cursor.fetchall():
    print(row)

cursor.execute("SELECT * FROM posts ORDER BY id DESC LIMIT 5")
print("Posts:")
for row in cursor.fetchall():
    print(row)
