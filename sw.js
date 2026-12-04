// fincosto — en sade service worker.
// Sadece kabuk dosyalarını (ikon, sayfa) önbelleğe alır; uygulama verisi her zaman canlı gelir.
var SURUM = 'fincosto-kabuk-v3';
var AYAR = 'fincosto-ayar';   // bildirim cihaz anahtarı ve uygulama adresi (sayfa yazar)
var DOSYALAR = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(SURUM).then(function (c) { return c.addAll(DOSYALAR); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== SURUM && k !== AYAR; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

// Kendi kabuk dosyalarımız: önce ağ, ağ yoksa önbellek. Diğer her şey (Apps Script) dokunulmadan geçer.
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== self.location.origin) return;
  e.respondWith(fetch(e.request).catch(function () {
    return caches.match(e.request, { ignoreSearch: true });
  }));
});

// ── Anlık bildirimler ──
// Sunucu boş (yüksüz) bildirim yollar; mesaj cihaz anahtarıyla uygulama sunucusundan alınır.
function ayar() {
  return caches.open(AYAR).then(function (c) { return c.match('ayar.json'); }).then(function (r) { return r ? r.json() : null; });
}
function goster(baslik, metin, veri, etiket) {
  return self.registration.showNotification(baslik || 'fincosto', {
    body: metin || '', icon: 'icon-192.png', badge: 'icon-192.png', tag: etiket || 'fincosto', data: veri || {}
  });
}
self.addEventListener('push', function (e) {
  e.waitUntil(ayar().then(function (a) {
    if (!a || !a.sir || !a.url) return [];
    return fetch(a.url + '?bildirim=' + a.sir, { credentials: 'omit' }).then(function (r) { return r.json(); })
      .then(function (j) { return (j && j.mesajlar) || []; });
  }).catch(function () { return []; }).then(function (m) {
    if (m.length) return Promise.all(m.map(function (x) { return goster(x.baslik, x.metin, { firma: x.firma, kart: x.kart }, x.id); }));
    // Mesaj önceki bildirimle birlikte alınmışsa: son bildirimi sessizce yenile (her push görünür bildirim ister)
    return self.registration.getNotifications().then(function (l) {
      var s = l[l.length - 1];
      if (s) return goster(s.title, s.body, s.data, s.tag);
      return goster('fincosto', 'Yeni bildiriminiz var.', {});
    });
  }));
});
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var d = e.notification.data || {};
  var url = new URL('./', self.registration.scope);
  if (d.firma) url.searchParams.set('f', d.firma);
  if (d.kart) url.searchParams.set('git', d.kart);
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (l) {
    for (var i = 0; i < l.length; i++) if ('navigate' in l[i]) return l[i].focus().then(function (c) { return c.navigate(url.href); });
    return self.clients.openWindow(url.href);
  }));
});
