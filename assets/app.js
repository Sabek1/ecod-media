'use strict';
const app = document.getElementById('app');
const navLinks = Array.from(document.querySelectorAll('.nav a'));
let CAT = null;

const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const all = () => (CAT ? CAT.movies.concat(CAT.series, CAT.channels) : []);
const find = (id) => all().filter((x) => x.id === id)[0];

function licLabel(lic) {
  const u = String(lic || '').toLowerCase();
  if (!u) return 'غير محدد';
  if (u.indexOf('publicdomain/zero') >= 0) return 'CC0 1.0 (ملكية عامة)';
  if (u.indexOf('publicdomain/mark') >= 0) return 'Public Domain Mark (ملكية عامة)';
  if (u.indexOf('licenses/by-sa/') >= 0) return 'CC BY-SA';
  if (u.indexOf('licenses/by/') >= 0) return 'CC BY';
  if (u.indexOf('gnu.org/licenses/fdl') >= 0) return 'GFDL';
  if (u.indexOf('fta') >= 0) return 'بث عام مجاني (FTA)';
  return 'ترخيص مفتوح';
}

function poster(it, cls) {
  const wrapCls = 'poster' + (cls ? ' ' + cls : '');
  const img = it.poster
    ? '<img loading="lazy" src="' + esc(it.poster) + '" alt="' + esc(it.name) + '" onerror="this.style.display=\'none\'">'
    : '';
  const ph = it.type === 'channel' ? '<div class="ph">بث مباشر</div>' : '<div class="ph">' + esc(it.name) + '</div>';
  return '<div class="' + wrapCls + '">' + img + ph + '</div>';
}

function linkOnly(it) { return it.type === 'channel' && it.embed !== 'allowed'; }

function card(it) {
  const lo = linkOnly(it);
  const sub = it.type === 'channel'
    ? (lo ? 'الموقع الرسمي' : (it.country || '')) + (it.category ? ' · ' + it.category : '')
    : (it.year || '') + (it.source ? ' · ' + it.source : '');
  const href = lo ? esc(it.official_url || it.source_url || '#') : ('#/title/' + encodeURIComponent(it.id));
  const extra = lo ? ' target="_blank" rel="noopener"' : '';
  return '<a class="card' + (it.type === 'channel' ? ' chan' : '') + '" href="' + href + '"' + extra + '>' +
    poster(it) + '<div class="body"><div class="name">' + esc(it.name) + '</div><div class="sub">' + esc(sub) + '</div></div></a>';
}

function grid(items, emptyText) {
  if (!items.length) return '<div class="empty">' + esc(emptyText || 'لا توجد نتائج') + '</div>';
  return '<div class="rail">' + items.map(card).join('') + '</div>';
}

function rail(title, items, more) {
  if (!items.length) return '';
  return '<section class="section"><h2>' + esc(title) + '</h2>' + grid(items) +
    (more ? '<p style="margin-top:14px"><a class="btn ghost" href="' + more + '">شاهد الكل</a></p>' : '') + '</section>';
}

function viewHome() {
  const f = CAT.movies[0] || CAT.series[0] || CAT.channels[0];
  const hero = f ? (
    '<section class="hero"><div class="main">' +
      '<h1>' + esc(f.name) + '</h1>' +
      '<p>' + esc((f.desc || '').slice(0, 220) || 'مشاهدة مباشرة من مصادر مفتوحة.') + '</p>' +
      '<a class="btn" href="#/watch/' + encodeURIComponent(f.id) + '">شاهد الآن</a>' +
    '</div><div class="side"><h3>إيه اللي في الموقع</h3><ul>' +
      (CAT.movies.length ? '<li>' + CAT.movies.length + ' فيلم من الملكية العامة</li>' : '') +
      (CAT.series.length ? '<li>' + CAT.series.length + ' مسلسل كلاسيكي</li>' : '') +
      (CAT.channels.length ? '<li>' + CAT.channels.length + ' قناة بث عام مجاني</li>' : '') +
      '<li>مشاهدة من غير تسجيل</li>' +
    '</ul></div></section>'
  ) : '';
  return hero +
    rail('أفلام مختارة', CAT.movies.slice(0, 12), '#/movies') +
    rail('مسلسلات', CAT.series.slice(0, 12), '#/series') +
    rail('قنوات مباشرة', CAT.channels.slice(0, 8), '#/channels');
}

let F = { genre: '', decade: '' };

function chipsRow(list, active, key) {
  return '<div class="chips">' + list.map(function (v) {
    const on = active === v ? ' style="border-color:var(--accent);color:var(--accent)"' : '';
    return '<button class="chip" data-f="' + key + '" data-v="' + esc(v) + '"' + on + '>' + esc(v || 'الكل') + '</button>';
  }).join('') + '</div>';
}

function viewMovies() {
  const genres = [''].concat(Array.from(new Set(CAT.movies.reduce(function (a, m) { return a.concat(m.genres || []); }, []))).sort());
  const decades = [''].concat(Array.from(new Set(CAT.movies.map(function (m) { return m.decade || ''; }).filter(Boolean))).sort());
  const items = CAT.movies.filter(function (m) {
    const g = !F.genre || (m.genres || []).indexOf(F.genre) >= 0;
    const d = !F.decade || m.decade === F.decade;
    return g && d;
  });
  return '<h1>أفلام <span class="chip">' + items.length + ' / ' + CAT.movies.length + '</span></h1>' +
    chipsRow(genres, F.genre, 'genre') + chipsRow(decades, F.decade, 'decade') +
    grid(items, 'مفيش نتائج بالفلاتر دي');
}

function viewList(kind, title) {
  if (kind === 'movies') return viewMovies();
  const items = kind === 'series' ? CAT.series : CAT.channels;
  return '<h1>' + esc(title) + ' <span class="chip">' + items.length + '</span></h1>' + grid(items, 'مفيش محتوى في القسم ده');
}

function viewSearch(q) {
  q = (q || '').trim().toLowerCase();
  if (!q) return '<h1>بحث</h1><div class="empty">اكتب كلمة في مربع البحث فوق</div>';
  const hits = all().filter((it) => (it.name || '').toLowerCase().indexOf(q) >= 0 || (it.desc || '').toLowerCase().indexOf(q) >= 0);
  return '<h1>نتائج «' + esc(q) + '» <span class="chip">' + hits.length + '</span></h1>' + grid(hits, 'مفيش نتائج للكلمة دي');
}

function viewTitle(id) {
  const it = find(id);
  if (!it) return '<div class="empty">الصفحة مش موجودة</div>';
  const chips = [it.year, it.country, it.category].filter(Boolean)
    .map((c) => '<span class="chip">' + esc(c) + '</span>').join('') + '<span class="chip">' + esc(licLabel(it.license)) + '</span>';
  return '<div class="detail">' + poster(it) + '<div>' +
    '<h1>' + esc(it.name) + '</h1><div class="chips">' + chips + '</div>' +
    '<p class="meta">المصدر: ' + esc(it.source) + ' · الترخيص: ' + esc(licLabel(it.license)) + '</p>' +
    '<p class="desc">' + esc(it.desc || '') + '</p>' +
    '<p style="margin-top:22px">' + (linkOnly(it)
      ? '<a class="btn" target="_blank" rel="noopener" href="' + esc(it.official_url || it.source_url) + '">شوف على الموقع الرسمي</a> '
      : '<a class="btn" href="#/watch/' + encodeURIComponent(it.id) + '">شاهد الآن</a> ') +
    (it.source_url ? '<a class="btn ghost" style="margin-inline-start:10px" target="_blank" rel="noopener" href="' + esc(it.source_url) + '">صفحة المصدر</a>' : '') +
    '</p></div></div>';
}

function viewWatch(id) {
  const it = find(id);
  if (!it) return '<div class="empty">المحتوى مش موجود</div>';
  if (linkOnly(it)) {
    return '<h1>' + esc(it.name) + '</h1>' +
      '<div class="notice">القناة دي مش بتتشغّل جوه بلاير الموقع. الهيئة مش ناشرة توثيق بيسمح بالـembed، ' +
      'فالمشاهدة من الموقع الرسمي مباشرة.</div>' +
      '<p style="margin-top:20px"><a class="btn" target="_blank" rel="noopener" href="' + esc(it.official_url || it.source_url) + '">شوف على الموقع الرسمي</a></p>';
  }
  return '<h1>' + esc(it.name) + '</h1>' +
    '<div class="player"><video id="v" controls playsinline poster="' + esc(it.poster || '') + '"></video></div>' +
    '<p class="notice">المصدر: ' + esc(it.source) + ' — الترخيص: ' + esc(licLabel(it.license)) + '. لو التشغيل مش شغال، افتح <a target="_blank" rel="noopener" href="' + esc(it.source_url || it.stream) + '">المصدر الأصلي</a>.</p>' +
    '<p style="margin-top:18px"><a class="btn ghost" href="#/title/' + encodeURIComponent(it.id) + '">تفاصيل العمل</a></p>';
}

function attachPlayer(it) {
  const v = document.getElementById('v');
  if (!v || !it) return;
  const src = it.stream;
  if (/\.m3u8(\?|$)/i.test(src)) {
    if (window.Hls && window.Hls.isSupported()) {
      const hls = new window.Hls({ lowLatencyMode: false });
      hls.loadSource(src);
      hls.attachMedia(v);
      window.__hls = hls;
    } else {
      v.src = src;
    }
  } else {
    v.src = src;
  }
  v.play().catch(function () {});
}

function hideEmptySections() {
  if (CAT && !CAT.series.length) {
    Array.from(document.querySelectorAll('.nav a')).forEach(function (a) {
      if (a.getAttribute('href') === '#/series') a.style.display = 'none';
    });
  }
}

function setNav(route) {
  navLinks.forEach(function (a) {
    const href = a.getAttribute('href').replace('#', '');
    a.classList.toggle('on', href === route);
  });
}

function render() {
  if (!CAT) return;
  const hash = location.hash.replace(/^#/, '') || '/';
  const parts = hash.split('/').filter(Boolean);
  let html = '';
  if (!parts.length) { html = viewHome(); setNav('/'); }
  else if (parts[0] === 'movies') { html = viewList('movies', 'أفلام'); setNav('/movies'); }
  else if (parts[0] === 'series') { html = viewList('series', 'مسلسلات'); setNav('/series'); }
  else if (parts[0] === 'channels') { html = viewList('channels', 'قنوات مباشرة'); setNav('/channels'); }
  else if (parts[0] === 'search') { html = viewSearch(decodeURIComponent(parts[1] || '')); setNav(''); }
  else if (parts[0] === 'title') { html = viewTitle(decodeURIComponent(parts[1] || '')); setNav(''); }
  else if (parts[0] === 'watch') { html = viewWatch(decodeURIComponent(parts[1] || '')); setNav(''); }
  else { html = '<div class="empty">الصفحة مش موجودة</div>'; setNav(''); }
  app.innerHTML = html;
  if (parts[0] === 'watch') attachPlayer(find(decodeURIComponent(parts[1] || '')));
  window.scrollTo(0, 0);
}

document.addEventListener('click', function (e) {
  const b = e.target.closest('[data-f]');
  if (!b) return;
  F[b.getAttribute('data-f')] = b.getAttribute('data-v');
  render();
});

document.getElementById('searchForm').addEventListener('submit', function (e) {
  e.preventDefault();
  const q = document.getElementById('q').value.trim();
  location.hash = '#/search/' + encodeURIComponent(q);
});

fetch('data/catalog.json', { cache: 'no-cache' })
  .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .then(function (d) {
    CAT = { movies: d.movies || [], series: d.series || [], channels: d.channels || [] };
    hideEmptySections();
    render();
    window.addEventListener('hashchange', render);
  })
  .catch(function (e) {
    app.innerHTML = '<div class="empty">تعذّر تحميل الكتالوج: ' + esc(e.message) + '</div>';
  });
