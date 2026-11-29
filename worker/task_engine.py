"""Local durable task queue. Only explicitly registered handlers can execute."""
import sqlite3
import json
import time
import uuid

class Queue:
    def __init__(self, path="colin.db"):
        self.db = sqlite3.connect(path, timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("""CREATE TABLE IF NOT EXISTS tasks (
          id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL,
          priority INTEGER NOT NULL, status TEXT NOT NULL, created REAL NOT NULL,
          result TEXT, lease REAL, token TEXT, attempts INTEGER DEFAULT 0)""")
        self.db.commit()

    def submit(self, kind, payload, priority=0):
        ident = str(uuid.uuid4())
        with self.db:
            self.db.execute("INSERT INTO tasks (id,kind,payload,priority,status,created) VALUES (?,?,?,?,?,?)",
                            (ident,kind,json.dumps(payload),priority,"queued",time.time()))
        return ident

    def claim(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            now = time.time()
            self.db.execute("UPDATE tasks SET status='failed',result='Lease expired' WHERE status='running' AND lease<? AND attempts>=3",(now,))
            self.db.execute("UPDATE tasks SET status='queued' WHERE status='running' AND lease<? AND attempts<3",(now,))
            row = self.db.execute("SELECT id,kind,payload FROM tasks WHERE status='queued' ORDER BY priority DESC,created LIMIT 1").fetchone()
            if not row:
                self.db.commit()
                return None
            token = str(uuid.uuid4())
            self.db.execute("UPDATE tasks SET status='running',lease=?,token=?,attempts=attempts+1 WHERE id=?",(now+120,token,row[0]))
            self.db.commit()
            return row[0],row[1],json.loads(row[2]),token
        except Exception:
            self.db.rollback()
            raise

    def finish(self, ident, token, status, result):
        if status not in ("succeeded","failed","awaiting_approval"):
            raise ValueError("Invalid status")
        with self.db:
            return self.db.execute("UPDATE tasks SET status=?,result=?,lease=NULL WHERE id=? AND token=? AND status='running'",(status,json.dumps(result),ident,token)).rowcount == 1

    def run_once(self):
        task = self.claim()
        if not task:
            return False
        ident,kind,payload,token = task
        try:
            if kind == "echo":
                self.finish(ident,token,"succeeded",payload)
            elif kind == "draft":
                from model import generate
                self.finish(ident,token,"succeeded",{"text":generate(payload["prompt"])})
            else:
                self.finish(ident,token,"awaiting_approval",{"reason":"No authorized handler"})
        except Exception as exc:
            self.finish(ident,token,"failed",str(exc))
        return True

if __name__ == "__main__":
    q = Queue()
    while True:
        if not q.run_once():
            time.sleep(2)
