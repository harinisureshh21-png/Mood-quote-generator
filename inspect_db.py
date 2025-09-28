import sqlite3

# Connect to your database
conn = sqlite3.connect("quotes.db")
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables:", tables)

# Check columns for a table
cursor.execute("PRAGMA table_info(mood_quotes);")
columns = cursor.fetchall()
print("Columns in mood_quotes:", columns)

conn.close()
