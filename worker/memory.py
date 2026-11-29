import sqlite3
import sys

def connect(path="colin_memory.db"):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS memory (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    return db

def remember(key, value, path="colin_memory.db"):
    if not key.strip() or len(key)>100 or len(value)>2000:
        raise ValueError("Invalid memory")
    with connect(path) as db:
        db.execute("INSERT OR REPLACE INTO memory VALUES (?,?)", (key,value))

def recall(path="colin_memory.db"):
    with connect(path) as db:
        return dict(db.execute("SELECT key,value FROM memory ORDER BY key LIMIT 30"))

def forget(key, path="colin_memory.db"):
    with connect(path) as db:
        db.execute("DELETE FROM memory WHERE key=?", (key,))

if __name__ == "__main__":
    if len(sys.argv)==4 and sys.argv[1]=="set":
        remember(sys.argv[2],sys.argv[3])
    elif len(sys.argv)==3 and sys.argv[1]=="forget":
        forget(sys.argv[2])
    elif sys.argv[1:]==["list"]:
        print(recall())
    else:
        raise SystemExit("Usage: memory.py set KEY VALUE | forget KEY | list")
