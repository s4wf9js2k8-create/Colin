import { initializeApp, getApps, getApp } from "firebase/app";
import { getAuth, GoogleAuthProvider } from "firebase/auth";
import { getFirestore } from "firebase/firestore";

const config = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
  authDomain: "colin-a.firebaseapp.com",
  projectId: "colin-a",
  storageBucket: "colin-a.firebasestorage.app",
  messagingSenderId: "845827583823",
  appId: "1:845827583823:web:aeeff061825b3978365f3a"
};
export const app = getApps().length ? getApp() : initializeApp(config);
export const auth = getAuth(app);
export const db = getFirestore(app);
export const googleProvider = new GoogleAuthProvider();
