# Colin first deployment (Windows)
1. In the existing Colin checkout run git pull. Install Node.js LTS if needed. Run npm install.
2. In Firebase Authentication > Users, sign in with your Google account using the Firebase web app (or create your user through a temporary local sign-in page). Copy your Firebase UID. Do not use your email as the UID.
3. Create .env.local with VITE_FIREBASE_API_KEY (exact web SDK key) and VITE_COLIN_OWNER_UID (your UID). Never put service account credentials in this file.
4. Copy firestore.owner.rules.template to firestore.rules locally and replace REPLACE_WITH_OWNER_UID with your UID. Review before publishing.
5. Run npm run build, then npx firebase-tools login and npx firebase-tools deploy --project colin-a --only hosting,firestore:rules. Keep Spark billing. Do not enable paid services.
6. Follow worker/CLOUD_SETUP.md for local Google Cloud Application Default Credentials and worker dependencies. Set COLIN_OWNER_UID to the same UID. Run python cloud_worker.py from worker with Ollama running.
7. Sign in to the hosted site and submit a short draft. Verify queued, running, succeeded and a result. Save a memory and submit a second task that references it. Check that another Google account cannot access the data.
The local worker must stay online. Cloud memory deletion and automatic planning are not implemented. No live deployment has been verified.
