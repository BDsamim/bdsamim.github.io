/* Shared script for facebook.html, instagram.html, tiktok.html.
   Content comes from data/<platform>.txt — one link per line, newest at the top.
   Optional category after a "|":  politics, international, trending, vlog  */

const PROFILES = {
  youtube:   "https://www.youtube.com/@BDsamimofficial",
  facebook:  "https://www.facebook.com/bdsamimfanpage",
  instagram: "https://www.instagram.com/bdsamimofficial",
  tiktok:    "https://www.tiktok.com/@bdsamim"
};
const PER_PAGE = 9;
const PLATFORM = document.body.dataset.platform;
const NAME = { facebook: 'Facebook', instagram: 'Instagram', tiktok: 'TikTok' }[PLATFORM];

const T = {
  bn: { home: 'হোম', about: 'পরিচিতি', kicker: 'কন্টেন্ট', title: NAME + ' ভিডিও',
        sub: NAME + '-এ পোস্ট করা সব ভিডিও, বিষয় অনুযায়ী সাজানো।', open: NAME + '-এ দেখুন ↗',
        follow: NAME + '-এ ফলো করুন', empty: 'এখনো কোনো ভিডিও যোগ করা হয়নি।', more: 'আরও দেখুন',
        cats: { all: 'সব', bdpol: 'বাংলাদেশের রাজনীতি', intl: 'আন্তর্জাতিক', trend: 'ট্রেন্ডিং', expat: 'ড্রাইভিং ও প্রবাস জীবন' } },
  en: { home: 'Home', about: 'About', kicker: 'Content', title: NAME + ' videos',
        sub: 'Everything posted on ' + NAME + ', sorted by topic.', open: 'Open on ' + NAME + ' ↗',
        follow: 'Follow on ' + NAME, empty: 'No videos added yet.', more: 'Load more',
        cats: { all: 'All', bdpol: 'Bangladesh Politics', intl: 'International', trend: 'Trending', expat: 'Driving & Expat Life' } }
};
const CAT_WORDS = {
  bdpol: ['politics', 'bdpol', 'রাজনীতি'], intl: ['international', 'intl', 'আন্তর্জাতিক'],
  trend: ['trending', 'trend', 'ট্রেন্ডিং'], expat: ['vlog', 'driving', 'expat', 'ভ্লগ', 'প্রবাস']
};

let lang = (() => { try { return localStorage.getItem('lang') || 'bn'; } catch (e) { return 'bn'; } })();
let cat = 'all', shown = PER_PAGE, items = [];
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function parse(text) {
  return text.split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#')).map(l => {
    const [url, c = ''] = l.split('|').map(x => x.trim());
    const w = c.toLowerCase();
    const key = Object.keys(CAT_WORDS).find(k => CAT_WORDS[k].some(x => w.includes(x))) || 'trend';
    return { url: /^https?:\/\//.test(url) ? url : 'https://' + url, cat: key };
  });
}

function embed(url) {
  let m;
  if (PLATFORM === 'facebook' && /facebook\.com|fb\.watch/.test(url)) {
    const video = /\/reel\/|\/videos\/|\/watch|fb\.watch|\/share\/[vr]\//.test(url);
    const src = 'https://www.facebook.com/plugins/' + (video ? 'video' : 'post') + '.php?href=' +
      encodeURIComponent(url) + '&show_text=' + (video ? 'false' : 'true') + '&width=500';
    return `<iframe class="${video ? 'h-fbv' : 'h-fbp'}" src="${esc(src)}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen title="Facebook"></iframe>`;
  }
  if (PLATFORM === 'instagram' && (m = url.match(/instagram\.com\/(?:[^\/]+\/)?(p|reels?|tv)\/([A-Za-z0-9_-]+)/))) {
    const kind = m[1].startsWith('reel') ? 'reel' : m[1];
    return `<iframe class="h-ig" src="https://www.instagram.com/${kind}/${m[2]}/embed/" loading="lazy" allowfullscreen title="Instagram"></iframe>`;
  }
  if (PLATFORM === 'tiktok' && (m = url.match(/tiktok\.com\/.*\/video\/(\d+)/))) {
    return `<iframe class="h-tt" src="https://www.tiktok.com/embed/v2/${m[1]}" loading="lazy" allow="encrypted-media; fullscreen" allowfullscreen title="TikTok"></iframe>`;
  }
  return `<a class="linkcard" href="${esc(url)}" target="_blank" rel="noopener">${esc(T[lang].open)}</a>`;
}

function render() {
  const t = T[lang];
  document.documentElement.lang = lang;
  document.title = 'BDsamim — ' + NAME;
  document.querySelectorAll('[data-t]').forEach(el => el.textContent = t[el.dataset.t]);
  document.querySelectorAll('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === lang));
  document.getElementById('filters').innerHTML = Object.keys(t.cats)
    .map(c => `<button data-cat="${c}" aria-pressed="${c === cat}">${t.cats[c]}</button>`).join('');
  const follow = document.getElementById('follow');
  follow.href = PROFILES[PLATFORM]; follow.textContent = t.follow;
  document.getElementById('foot').innerHTML = ['youtube', 'facebook', 'instagram', 'tiktok']
    .map(p => `<a href="${PROFILES[p]}" target="_blank" rel="noopener">${p === 'tiktok' ? 'TikTok' : p === 'youtube' ? 'YouTube' : p[0].toUpperCase() + p.slice(1)}</a>`).join('');
  document.getElementById('yr').textContent = new Date().getFullYear();
  const list = items.filter(i => cat === 'all' || i.cat === cat);
  document.getElementById('grid').innerHTML = list.slice(0, shown).map(i => `
    <article class="post">${embed(i.url)}
      <div class="body"><span class="cat">${t.cats[i.cat]}</span>
      <a class="date" href="${esc(i.url)}" target="_blank" rel="noopener">${esc(t.open)}</a></div>
    </article>`).join('');
  const empty = document.getElementById('empty');
  empty.hidden = list.length > 0; empty.textContent = t.empty;
  document.getElementById('more').hidden = list.length <= shown;
}

document.addEventListener('click', e => {
  const l = e.target.closest('[data-lang]'), c = e.target.closest('[data-cat]');
  if (l) { lang = l.dataset.lang; try { localStorage.setItem('lang', lang); } catch (_) {} render(); }
  if (c) { cat = c.dataset.cat; shown = PER_PAGE; render(); }
  if (e.target.id === 'more') { shown += PER_PAGE; render(); }
});

/* Auto-category for posts fetched automatically (same rules as the home page) */
const RULES = [
  ['expat', ['vlog','ভ্লগ','driving','ড্রাইভিং','প্রবাস জীবন','expat life','abha','আবহা','khamis','খামিস','road trip']],
  ['bdpol', ['bangladesh politic','রাজনীতি','নির্বাচন','election','বিএনপি','bnp','আওয়ামী','awami','জামায়াত','jamaat','এনসিপি','ncp','ইউনূস','yunus','তারেক','সংসদ','সরকার','#bdpolitics']],
  ['intl',  ['international','আন্তর্জাতিক','world','বিশ্ব','ভারত','india','আমেরিকা','america','usa','trump','ট্রাম্প','ইরান','iran','ইসরায়েল','israel','গাজা','gaza','ফিলিস্তিন','palestine','রাশিয়া','russia','ইউক্রেন','ukraine','চীন','china','পাকিস্তান','pakistan']],
];
function classify(text) {
  const t = (text || '').toLowerCase();
  for (const [c, words] of RULES) if (words.some(w => t.includes(w.toLowerCase()))) return c;
  return 'trend';
}

/* Newest upload first (like YouTube), strictly by date: every dated item
   (automatic .json posts, plus manual links whose date can be derived —
   TikTok video IDs embed their upload timestamp) is merged, de-duplicated
   and sorted newest-first, so the single most recent upload is always at
   the very top. Manual/undated links never outrank a dated upload: they
   follow, in file order. A manual link that duplicates an automatic post
   keeps that post's date instead of dropping to the bottom. */
function derivedTs(url) {
  const m = url.match(/tiktok\.com\/.*\/video\/(\d+)/);
  if (m) { try { return Number(BigInt(m[1]) >> 32n) * 1000; } catch (e) {} }
  return -Infinity;
}
Promise.all([
  fetch('data/' + PLATFORM + '.txt', { cache: 'no-cache' }).then(r => r.ok ? r.text() : '').catch(() => ''),
  fetch('data/' + PLATFORM + '.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : []).catch(() => [])
]).then(([txt, auto]) => {
  const norm = u => u.replace(/\/+$/, '');
  const ts = a => { const v = Date.parse(a.published || a.date || a.created_at || ''); return isNaN(v) ? derivedTs(a.url) : v; };
  const byUrl = new Map();
  const add = item => {
    const k = norm(item.url), prev = byUrl.get(k);
    if (!prev) { byUrl.set(k, item); return; }
    // duplicate: keep the dated copy's timestamp (and its position source)
    if (prev._ts === -Infinity && item._ts !== -Infinity) { prev._ts = item._ts; prev._i = item._i; }
  };
  (Array.isArray(auto) ? auto : []).filter(a => a.url)
    .forEach((a, i) => add({ url: a.url, cat: classify(a.title + ' ' + a.caption), _ts: ts(a), _i: i }));
  parse(txt).forEach((m, i) => add({ url: m.url, cat: m.cat, _ts: derivedTs(m.url), _i: 100000 + i }));
  items = [...byUrl.values()].sort((x, y) =>
    ((x._ts === -Infinity) - (y._ts === -Infinity)) || (y._ts - x._ts) || (x._i - y._i));
  render();
});
render();
