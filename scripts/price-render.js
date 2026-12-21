// Render helpers that put the single price snapshot on the page.
// Kept out of build.js so the build stays a wiring script (build.js has a size guard).
const fs = require('fs');
const path = require('path');
const priceFmt = require('./market-time.js');

// Homepage marquee symbols (order = display order; the list is duplicated for the loop)
const TICKER_TAPE = ['NVDA', 'PLTR', 'AVGO', 'AMD', 'GOOGL', 'META', 'MSFT', 'AMZN', 'TSLA', 'MU'];

function tickerItemHtml(sym, prices) {
  const p = prices[sym] || {};
  const up = p.changePercent != null ? p.changePercent >= 0 : null;
  const prc = priceFmt.fmtPrice(p.price);
  const chg = priceFmt.fmtChange(p.changePercent);
  return `<span class="ticker-item"><span class="ticker-sym">${sym}</span>` +
    `<span class="ticker-prc" data-price="${sym}">${prc}</span>` +
    `<span class="ticker-chg${up === null ? '' : (up ? ' up' : ' down')}" data-change="${sym}">${chg}</span></span>`;
}

// Inject the homepage ticker tape, the visible "Prices as of ..." labels and the
// Trending timestamp from the snapshot — no hardcoded prices in _backup_dist.
function injectHomepagePrices(indexHtml, prices, priceAsOf) {
  const label = (priceAsOf && priceAsOf.label) || 'last close';
  if (indexHtml.includes('<!-- TICKER_TAPE_ITEMS -->')) {
    const onePass = TICKER_TAPE.map((s) => tickerItemHtml(s, prices)).join('');
    indexHtml = indexHtml.replace('<!-- TICKER_TAPE_ITEMS -->', onePass + onePass);
  }
  indexHtml = indexHtml.replace(/>Prices as of last close</, `>Prices as of ${label}<`);
  indexHtml = indexHtml.replace(
    '</h2>\n          <a href="/stocks/" class="trending-view-all">',
    `</h2>\n          <span class="trending-asof" data-price-asof>Prices as of ${label}</span>\n          <a href="/stocks/" class="trending-view-all">`);
  return indexHtml;
}

// Signal Highlights: price/change from the snapshot; upside recomputed against it.
function highlightView(h, prices) {
  const snap = prices[h.ticker] || {};
  const curPrice = snap.price != null ? Number(Number(snap.price).toFixed(2)) : Number(h.currentPrice);
  const curChange = snap.changePercent != null ? Number(Number(snap.changePercent).toFixed(2)) : Number(h.changePercent);
  const fvPrice = Number(h.fairValue && h.fairValue.price);
  const curUpside = fvPrice && curPrice ? (((fvPrice / curPrice) - 1) * 100) : null;
  return {
    curPrice,
    curChange,
    dir: curChange >= 0 ? 'up' : 'down',
    upsideStr: curUpside != null
      ? (curUpside >= 0 ? '+' : '') + curUpside.toFixed(1) + '%'
      : (h.fairValue && h.fairValue.upside),
  };
}

// Article stat tables: cells marked data-live-ticker + data-live-field="price" were
// frozen at authoring time. Re-render them from the snapshot so an article can't show
// a different price for NVDA than /stocks/NVDA/.
function normalizeStatCells(bodyHtml, prices) {
  return bodyHtml.replace(
    /<td([^>]*data-live-ticker="([A-Za-z.]+)"[^>]*data-live-field="price"[^>]*)>([\s\S]*?)<\/td>/g,
    (whole, attrs, sym) => {
      const q = prices[sym.toUpperCase()];
      if (!q || q.price == null) return whole;
      const pct = q.changePercent;
      const chip = pct != null
        ? ` <span class="stat-live-chip ${pct >= 0 ? 'up' : 'down'}">${pct >= 0 ? '+' : ''}${Number(pct).toFixed(2)}%</span>`
        : '';
      return `<td${attrs}>$${Number(q.price).toFixed(2)}${chip}</td>`;
    });
}

// Mid-article newsletter signup — injected after the 3rd paragraph of every article.
function injectArticleNewsletter(bodyHtml) {
  if (!bodyHtml || bodyHtml.indexOf('article-newsletter') !== -1) return bodyHtml;
  const block = `<div class="article-newsletter" data-newsletter data-source="article">` +
    `<div class="article-newsletter-kicker">The Signal Newsletter</div>` +
    `<h3 class="article-newsletter-title">Get the market-moving Signal in your inbox</h3>` +
    `<p class="article-newsletter-desc">Weekly intelligence on AI, defense, space and cyber names &mdash; the same research that drives our coverage, free.</p>` +
    `<form class="newsletter-form" data-newsletter-form novalidate>` +
    `<input class="newsletter-input" type="email" name="email" placeholder="you@domain.com" autocomplete="email" required aria-label="Email address">` +
    `<button class="newsletter-btn" type="submit">Subscribe</button>` +
    `</form>` +
    `<p class="newsletter-status" data-newsletter-status role="status" aria-live="polite"></p>` +
    `<p class="article-newsletter-note">Free subscription. <a href="/pricing/">Signal Premium</a> members get the priority daily edition.</p>` +
    `</div>`;
  let idx = -1, from = 0, count = 0;
  while (count < 3) {
    const next = bodyHtml.indexOf('</p>', from);
    if (next === -1) break;
    idx = next + 4;
    from = idx;
    count++;
  }
  if (idx === -1) return bodyHtml + block;
  return bodyHtml.slice(0, idx) + block + bodyHtml.slice(idx);
}

// SVS page: bake data/portfolio-returns.json into the HTML (return cards + hero
// numbers pre-rendered, JSON inlined for the chart/holdings script) so the page can
// never sit on "Loading portfolio data..." when JS or the fetch fails.
function prerenderSvs(svsContent, rootDir) {
  const ROOT = rootDir || path.join(__dirname, '..');
  const jsonPath = path.join(ROOT, 'data', 'portfolio-returns.json');
  if (!fs.existsSync(jsonPath)) return svsContent;
  const d = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
  const periods = d.periods || {};
  const order = ['sinceInception', 'ytd', 'oneYear'];
  const labels = { sinceInception: 'Since Inception', ytd: 'Year to Date', oneYear: 'Trailing 12 Months' };
  const pct = (v) => (v >= 0 ? '+' : '') + Number(v).toFixed(1) + '%';
  const abs = (v) => Math.abs(Number(v)).toFixed(1);
  let cards = '';
  for (const key of order) {
    const p = periods[key];
    if (!p) continue;
    cards += '<div class="svs-card">' +
      '<div class="svs-card-label">' + (labels[key] || p.label || key) + '</div>' +
      '<div class="svs-card-return">' + pct(p.portfolioReturn) + '</div>' +
      '<div class="svs-card-vs">vs SPY <span>' + pct(p.spyReturn) + '</span> (' + (p.vsSPY >= 0 ? '▲' : '▼') + ' ' + abs(p.vsSPY) + '%)</div>' +
      '<div class="svs-card-vs">vs QQQ <span>' + pct(p.qqqReturn) + '</span> (' + (p.vsQQQ >= 0 ? '▲' : '▼') + ' ' + abs(p.vsQQQ) + '%)</div>' +
      '</div>';
  }
  svsContent = svsContent.replace(
    /<div class="svs-grid" id="svsCards">[\s\S]*?<\/div>/,
    '<div class="svs-grid" id="svsCards">' + cards + '</div>');
  const si = periods.sinceInception;
  if (si) {
    svsContent = svsContent.replace(/(<p class="return-value" id="heroReturnValue">)[\s\S]*?(<\/p>)/, '$1' + pct(si.portfolioReturn) + '$2');
    svsContent = svsContent.replace(/(<span id="heroBenchmarkValue">)[\s\S]*?(<\/span>)/, '$1' + pct(si.spyReturn) + '$2');
    svsContent = svsContent.replace(/(<strong id="heroAlphaValue"[^>]*>)[\s\S]*?(<\/strong>)/, '$1' + pct(si.vsSPY) + '$2');
  }
  if (!svsContent.includes('id="svsData"')) {
    const inlineTag = '  <script id="svsData" type="application/json">' +
      JSON.stringify(d).replace(/<\//g, '<\\/') + '</' + 'script>\n';
    svsContent = svsContent.replace(
      /  <!-- ════════════════════════════════════════════════\n       SCROLL REVEAL \+ DYNAMIC PORTFOLIO DATA/,
      inlineTag + '  <!-- ════════════════════════════════════════════════\n       SCROLL REVEAL + DYNAMIC PORTFOLIO DATA');
  }
  console.log(`  ✅ Signal vs. Street: portfolio data pre-rendered (${cards ? '3 cards' : 'no cards'})`);
  return svsContent;
}

module.exports = {
  TICKER_TAPE,
  tickerItemHtml,
  injectHomepagePrices,
  highlightView,
  normalizeStatCells,
  injectArticleNewsletter,
  prerenderSvs,
};
