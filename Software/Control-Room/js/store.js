// @ts-check
// The Robot Control Room: your own robots and arenas, kept in this browser (IndexedDB), so the
// app works when it's hosted somewhere that can't save (GitHub Pages, any static site).
// Each record: { key: "<kind>/<file>", kind: "robots" | "arenas", file, text, saved }.
// If the browser won't store anything (a private window, storage blocked), it says so and
// keeps them for this visit only.

const DB = "robot-control-room", STORE = "configs";
/** @type {Map<string, {kind: string, file: string, text: string, saved: string}>} */
const memory = new Map();
/** @type {IDBDatabase | null} */
let db = null;
/** true if records survive closing the page */
export let lasting = false;

/** @template T @param {IDBRequest<T>} req @returns {Promise<T>} */
const done = req => new Promise((ok, fail) => { req.onsuccess = () => ok(req.result); req.onerror = () => fail(req.error); });

/** Open the store and read everything in it. Never throws. */
export async function openStore() {
  try {
    const req = indexedDB.open(DB, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE, { keyPath: "key" });
    db = await done(req);
    const all = await done(db.transaction(STORE).objectStore(STORE).getAll());
    for (const r of all) memory.set(r.key, r);
    lasting = true;
  } catch (e) { db = null; lasting = false; }
  return [...memory.values()];
}

/** Keep one. @param {string} kind @param {string} file @param {string} text */
export async function keep(kind, file, text) {
  const r = { key: kind + "/" + file, kind, file, text, saved: new Date().toISOString().slice(0, 16).replace("T", " ") };
  memory.set(r.key, r);
  if (db) try { await done(db.transaction(STORE, "readwrite").objectStore(STORE).put(r)); } catch (e) { lasting = false; }
}

/** Forget one. @param {string} kind @param {string} file */
export async function forget(kind, file) {
  memory.delete(kind + "/" + file);
  if (db) try { await done(db.transaction(STORE, "readwrite").objectStore(STORE).delete(kind + "/" + file)); } catch (e) {}
}

/** Everything kept, for one kind. @param {string} kind */
export const kept = kind => [...memory.values()].filter(r => r.kind === kind);

/** Can this copy of the app write to the project? Only when served by serve.py on this PC. */
export async function canSave() {
  try { const r = await fetch("/api/info", { cache: "no-store" }); return r.ok && (await r.json()).save === true; }
  catch (e) { return false; }
}
