// Keeps the app shell available offline. Checks always go to the Satark server.
const CACHE = "satark-v4";
const SHELL = ["/", "/static/app.css?v=4", "/static/app.js?v=4", "/static/icon.svg", "/manifest.webmanifest"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))));
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  // Shared from another app: move the text into the URL fragment, which never reaches a server.
  if (e.request.method === "POST" && url.pathname === "/share") {
    e.respondWith((async () => {
      const form = await e.request.formData();
      const text = ["title", "text", "url"].map((k) => form.get(k)).filter(Boolean).join("\n");
      const image = form.get("image");
      if (!text && image && image.size) {
        // Keep the screenshot on the phone until the page uploads it for checking.
        const cache = await caches.open("satark-shared");
        await cache.put("/shared-image", new Response(image, { headers: { "Content-Type": image.type || "image/png" } }));
        return Response.redirect("/#share-image", 303);
      }
      return Response.redirect("/#share=" + encodeURIComponent(text), 303);
    })());
    return;
  }
  if (e.request.method !== "GET" || url.pathname.startsWith("/api/")) return;
  // Network first, so a new version shows up; fall back to the cached shell.
  e.respondWith(
    fetch(e.request).then((res) => {
      const copy = res.clone();
      if (res.ok && url.origin === location.origin) caches.open(CACHE).then((c) => c.put(url.pathname === "/" ? "/" : e.request, copy));
      return res;
    }).catch(() => caches.match(url.pathname === "/" ? "/" : e.request))
  );
});
