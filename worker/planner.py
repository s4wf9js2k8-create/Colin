"""Suggest one low-risk draft per daily cycle; no external actions."""
import datetime
import json
from memory import recall
from model import generate
from task_engine import Queue

def plan_once(queue):
    day = datetime.date.today().isoformat()
    key = "daily-plan:" + day
    queue.db.execute("CREATE TABLE IF NOT EXISTS planner_runs (day TEXT PRIMARY KEY)")
    queue.db.commit()
    if queue.db.execute("SELECT 1 FROM planner_runs WHERE day=?", (key,)).fetchone():
        return False
    if not recall():
        return False
    prompt = ("Using the saved memory, identify one useful low-risk planning or drafting task. "
              "Produce the actual draft or plan, not an external action. Do not invent deadlines.")
    import uuid, time
    with queue.db:
        inserted = queue.db.execute("INSERT OR IGNORE INTO planner_runs VALUES (?)", (key,)).rowcount
        if inserted:
            queue.db.execute("INSERT INTO tasks (id,kind,payload,priority,status,created) VALUES (?,?,?,?,?,?)",
                (str(uuid.uuid4()), "draft", json.dumps({"prompt":prompt}), -1, "queued", time.time()))
    return bool(inserted)

if __name__ == "__main__":
    import time
    q = Queue()
    while True:
        plan_once(q)
        if not q.run_once():
            time.sleep(10)
