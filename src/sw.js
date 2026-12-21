/* Service worker for the installable, offline study site (2026-12-15). build.py copies this file to docs/sw.js
   and fills in __VERSION__, __SHELL__ and __FILES__ ({"audio/AUD-….mp3": "<content hash>", …}).
   Caches:
     alh-shell-<version>  the page (network first, so a new deploy shows up) + icons + manifest
     alh-media            audio, pictures, PDFs, saved under "<path>?v=<hash>" (kept across versions; a copy whose hash
                          changed or whose file is gone is deleted when a new version starts)
     alh-ext              Google Fonts + pdf.js from the CDN (first copy kept) */
const VERSION = "__VERSION__";
const SHELL = "alh-shell-" + VERSION, MEDIA = "alh-media", EXT = "alh-ext";
const SHELL_FILES = __SHELL__;
const FILES = __FILES__;
const BASE = new URL("./", self.registration.scope).href;
const PAGE = BASE;  // the page itself is cached under the folder URL
const keyOf = rel => BASE + rel + "?v=" + FILES[rel];
const EXT_HOSTS = ["fonts.googleapis.com", "fonts.gstatic.com", "cdnjs.cloudflare.com"];

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const c = await caches.open(SHELL);
    await Promise.all([PAGE, ...SHELL_FILES.map(f => BASE + f)].map(async u => {
      try { const r = await fetch(u, {cache: "reload"}); if (r.ok) await c.put(u, r); } catch {}
    }));
    // the last page copy from the old version, in case this install ran offline
    if (!(await c.match(PAGE))) { const old = await caches.match(PAGE); if (old) await c.put(PAGE, old); }
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith("alh-shell-") && k !== SHELL) await caches.delete(k);
    const m = await caches.open(MEDIA);
    for (const req of await m.keys()) {  // drop saved files that changed (new hash) or were removed
      const u = new URL(req.url), rel = u.href.slice(BASE.length).split("?")[0];
      if (!FILES[rel] || u.searchParams.get("v") !== FILES[rel]) await m.delete(req);
    }
    await self.clients.claim();
  })());
});

self.addEventListener("message", e => { if (e.data === "version") e.source?.postMessage({version: VERSION}); });

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === self.location.origin && url.href.startsWith(BASE)) {
    const rel = url.href.slice(BASE.length).split(/[?#]/)[0];
    if (FILES[rel]) return e.respondWith(media(req, rel, url, e));
    if (rel === "" || rel === "index.html") return e.respondWith(page(req, e));
    return e.respondWith(caches.match(req, {ignoreSearch: true}).then(r => r || fetch(req)));
  }
  if (EXT_HOSTS.includes(url.hostname)) e.respondWith(ext(req, e));
});

/* The page: try the network for up to 4 s (so a new deploy shows), else the saved copy. */
async function page(req, e) {
  const c = await caches.open(SHELL);
  const net = fetch(req.url.split("#")[0], {cache: "no-cache"}).then(async r => {
    if (r.ok) await c.put(PAGE, r.clone());
    return r;
  });
  e.waitUntil(net.catch(() => {}));
  if (/[?&](check|fresh)=/.test(new URL(req.url).search)) return net;  // Settings: "Check now" / "Refresh the whole app" want the live page
  const saved = await c.match(PAGE) || await caches.match(PAGE);
  if (!saved) return net;
  return Promise.race([net.catch(() => saved), new Promise(ok => setTimeout(() => ok(saved), 4000))]);
}

/* Audio, pictures, PDFs: the saved copy if there is one (with byte ranges for <audio>), else the network.
   A file fetched from the network is saved too (a voice note played once stays available offline). */
async function media(req, rel, url, e) {
  const c = await caches.open(MEDIA), key = keyOf(rel);
  const hit = await c.match(key);
  const range = req.headers.get("range");
  if (hit) return range ? ranged(hit, range) : hit;
  const pageManaged = url.searchParams.has("v");  // the page's "Download for offline" saves those itself
  if (!pageManaged) {
    e.waitUntil((async () => {
      try {
        const r = await fetch(BASE + rel);  // full file, also when <audio> asked for a range
        if (r.ok && r.status === 200) await c.put(key, r);
      } catch {}
    })());
  }
  return fetch(req);
}

async function ranged(res, range) {
  const buf = await res.arrayBuffer(), size = buf.byteLength;
  const m = /bytes=(\d*)-(\d*)/.exec(range);
  let start = m && m[1] ? +m[1] : 0, end = m && m[2] ? +m[2] : size - 1;
  if (m && !m[1] && m[2]) { start = Math.max(0, size - +m[2]); end = size - 1; }
  end = Math.min(end, size - 1);
  if (start >= size || start > end) return new Response(null, {status: 416, headers: {"Content-Range": `bytes */${size}`}});
  return new Response(buf.slice(start, end + 1), {status: 206, statusText: "Partial Content", headers: {
    "Content-Type": res.headers.get("Content-Type") || "audio/mpeg",
    "Content-Range": `bytes ${start}-${end}/${size}`, "Content-Length": String(end - start + 1), "Accept-Ranges": "bytes"}});
}

/* Fonts and pdf.js: the first copy is kept. An opaque copy can't answer a CORS request, so those go to the network. */
async function ext(req, e) {
  const c = await caches.open(EXT);
  const hit = await c.match(req);
  if (hit && !(hit.type === "opaque" && req.mode === "cors")) return hit;
  try {
    const r = await fetch(req);
    if (r.ok || r.type === "opaque") e.waitUntil(c.put(req, r.clone()));
    return r;
  } catch (err) {
    if (hit) return hit;
    throw err;
  }
}
