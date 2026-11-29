import { initializeApp } from 'firebase/app';
import { initializeAuth, indexedDBLocalPersistence, browserLocalPersistence, signInAnonymously } from 'firebase/auth';
import { getFunctions, httpsCallable } from 'firebase/functions';

window.duckConnect = async function (config) {
  const app = initializeApp(config);
  const auth = initializeAuth(app, { persistence: [indexedDBLocalPersistence, browserLocalPersistence] });
  const functions = getFunctions(app, 'asia-southeast1');
  return async function (name, data) {
    await auth.authStateReady();
    if (!auth.currentUser) await signInAnonymously(auth);
    return (await httpsCallable(functions, name, { timeout: 30000 })(data)).data;
  };
};
