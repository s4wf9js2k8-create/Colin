"""Run one trusted local worker using Application Default Credentials.
Requires google-cloud-firestore and explicit COLIN_OWNER_UID.
Only draft jobs are supported; never executes arbitrary commands.
"""
import os
import time
import uuid
from datetime import datetime, timedelta, timezone
from google.cloud import firestore
from model import generate
from memory import remember

def run():
    uid = os.environ["COLIN_OWNER_UID"]
    db = firestore.Client(project="colin-a")
    owner = db.collection("users").document(uid)
    jobs = owner.collection("tasks")
    @firestore.transactional
    def claim(tx, ref, token):
        data = ref.get(transaction=tx).to_dict() or {}
        now = datetime.now(timezone.utc)
        if data.get("status") != "queued" and not (
            data.get("status") == "running" and data.get("lease", now) < now):
            return None
        if data.get("attempts", 0) >= 3:
            tx.update(ref, {"status":"failed","result":"Retry limit reached"})
            return None
        prompt = data.get("prompt")
        if data.get("kind") != "draft" or not isinstance(prompt,str) or not 0<len(prompt)<=12000:
            tx.update(ref, {"status":"failed","result":"Unsupported task"})
            return None
        tx.update(ref, {"status":"running","token":token,"lease":now+timedelta(minutes=3),
                        "attempts":data.get("attempts",0)+1})
        return prompt
    @firestore.transactional
    def finish(tx, ref, token, status, result):
        data = ref.get(transaction=tx).to_dict() or {}
        if data.get("token")==token and data.get("status")=="running":
            tx.update(ref, {"status":status,"result":result,"finished":firestore.SERVER_TIMESTAMP})
    while True:
        try:
            for doc in owner.collection("memory").limit(30).stream():
                data=doc.to_dict()
                value=data.get("value")
                if isinstance(value,str) and len(value)<=2000 and len(doc.id)<=100:
                    remember(doc.id,value)
            for status in ("queued","running"):
                for doc in jobs.where("status","==",status).limit(10).stream():
                    token=str(uuid.uuid4())
                    prompt=claim(db.transaction(),doc.reference,token)
                    if prompt is None:
                        continue
                    try:
                        result=generate(prompt)
                        outcome="succeeded"
                    except Exception:
                        result="Local model failed; check worker and Ollama."
                        outcome="failed"
                    finish(db.transaction(),doc.reference,token,outcome,result)
        except Exception as exc:
            print("Cloud worker error:",type(exc).__name__,flush=True)
        time.sleep(60)

if __name__=="__main__":
    run()
