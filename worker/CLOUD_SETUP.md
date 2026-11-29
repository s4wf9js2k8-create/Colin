# Cloud worker
The existing SQLite worker is unchanged. This separate worker processes Firestore draft tasks and imports explicitly saved cloud memory. It requires a running Windows PC and Ollama.

Install with `python -m pip install -r requirements-cloud.txt`. Configure Google Cloud Application Default Credentials locally using a trusted account with Firestore access to colin-a. Never commit credentials. Set COLIN_OWNER_UID to the Firebase Authentication UID of the intended owner. Run `python cloud_worker.py`.

The worker uses users/{uid}/tasks documents with kind=draft, prompt, status=queued. Results are written to the same document. Memory documents under users/{uid}/memory use a value string. Cloud memory imports are additive; deletion is not yet synchronized. The worker polls every 60 seconds and uses transactional leases. Only drafts execute. Firestore rules remain deny-all for web clients until owner-only access is configured. Admin credentials bypass rules; keep them local. No paid services are required by this design, but quotas apply. No live integration test has been performed.
