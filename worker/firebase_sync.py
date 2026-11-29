"""Optional Firestore worker. Uses local Google application default credentials.
Run only against your own project. Never commit credentials.
"""
import os
import time
from datetime import datetime, timezone, timedelta
import firebase_admin
from firebase_admin import firestore
from model import generate

def main():
    uid = os.environ["COLIN_OWNER_UID"]
    firebase_admin.initialize_app(options={"projectId": "colin-a"})
    db = firestore.client()
    tasks = db.collection("users").document(uid).collection("tasks")

    @firestore.transactional
    def claim(tx, ref):
        snap = ref.get(transaction=tx)
        data = snap.to_dict() or {}
        if data.get("status") != "queued":
            return None
        prompt = data.get("prompt")
        if data.get("kind") != "draft" or not isinstance(prompt, str) or not 0 < len(prompt.strip()) <= 12000:
            tx.update(ref, {"status": "rejected"})
            return None
        tx.update(ref, {"status": "running", "started": firestore.SERVER_TIMESTAMP})
        return prompt

    while True:
        try:
            for snap in tasks.where("status", "==", "queued").limit(5).stream():
                prompt = claim(db.transaction(), snap.reference)
                if prompt is None:
                    continue
                try:
                    result = generate(prompt)
                    update = {"status": "succeeded", "result": result[:100000]}
                except Exception:
                    update = {"status": "failed", "result": "Local model failed; inspect worker locally."}
                update["finished"] = firestore.SERVER_TIMESTAMP
                snap.reference.update(update)
        except Exception as exc:
            print("Sync error:", type(exc).__name__, flush=True)
        time.sleep(30)

if __name__ == "__main__":
    main()
