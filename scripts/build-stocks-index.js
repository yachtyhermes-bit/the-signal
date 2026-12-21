#!/usr/bin/env node
// The Signal — Stocks Index Page Builder
// Generates /stocks/index.html with all tracked stocks and search

const fs = require('fs');
const path = require('path');
const marketTime = require('./market-time.js');

const ROOT = path.join(__dirname, '..');
const DATA = path.join(ROOT, 'data');
const DIST = path.join(ROOT, 'dist');

function esc(s) { return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

// Load data
const financialsPath = path.join(DATA, 'financials.json');
const pricesPath = path.join(DATA, 'prices.json');

if (!fs.existsSync(financialsPath)) {
  console.error('ERROR: data/financials.json not found');
  process.exit(1);
}

const financials = JSON.parse(fs.readFileSync(financialsPath, 'utf8'));
const prices = fs.existsSync(pricesPath) ? JSON.parse(fs.readFileSync(pricesPath, 'utf8')) : {};
const priceAsOfLabel = marketTime.priceAsOf(prices).label;
const symbols = Object.keys(financials);

console.log(`📊 Building stocks index for ${symbols.length} tickers...`);

// Build stock list data for JS
const stockListData = symbols.map(sym => {
  const fin = financials[sym];
  const name = (fin && fin.company && fin.company.name) || sym;
  const sector = (fin && fin.company && fin.company.sector) || '';
  const price = prices[sym];
  const isPrivate = (fin && fin.company && fin.company.isPrivate) || (price && price.isPrivate);

  // Moat data
  let moatRating = 'None';
  let moatClass = 'none';
  const moatPath = path.join(DATA, `moat-${sym}.json`);
  if (fs.existsSync(moatPath)) {
    try {
      const moatData = JSON.parse(fs.readFileSync(moatPath, 'utf8'));
      moatRating = moatData.rating || 'None';
      moatClass = moatRating === 'Wide' ? 'wide' : (moatRating === 'Narrow' ? 'narrow' : 'none');
    } catch (_) {}
  }

  const moatBadge = moatRating === 'Wide' ? '🛡️ Strong Edge' : (moatRating === 'Narrow' ? '🛡️ Defensible Edge' : '');

  if (isPrivate) {
    return { sym, name, sector, price: 'Private Company', change: 'No Public Data', changeClass: 'private', isPrivate: true, moatRating, moatClass, moatBadge };
  }

  const priceVal = price && price.price != null ? price.price : null;
  const changePct = price && price.changePercent != null ? price.changePercent : null;
  if (priceVal == null && changePct == null) {
    // No data available — treat like private/no-data rather than showing broken dashes
    return { sym, name, sector, price: 'Private Company', change: 'No Public Data', changeClass: 'private', isPrivate: true, moatRating, moatClass, moatBadge };
  }
  const priceStr = priceVal != null ? '$' + priceVal.toFixed(2) : '—';
  const changeStr = changePct != null ? (changePct >= 0 ? '+' : '') + changePct.toFixed(2) + '%' : '—';
  const changeClass = changePct != null ? (changePct >= 0 ? 'positive' : 'negative') : '';

  return { sym, name, sector, price: priceStr, change: changeStr, changeClass, isPrivate: false, moatRating, moatClass, moatBadge };
});

// Build stock cards HTML — slim row layout
const cardsHtml = stockListData.map(s => {
  return `<a href="/stocks/${esc(s.sym.toUpperCase())}/" class="stocks-card" data-ticker="${esc(s.sym)}">
    <div class="stocks-card-left">
      <span class="stocks-card-ticker">$${esc(s.sym)}</span>
      <span class="stocks-card-name">${esc(s.name)}</span>
    </div>
    <div class="stocks-card-right">
      <span class="stocks-card-price" data-price="${esc(s.sym)}">${esc(s.price)}</span>
      <span class="stocks-card-change ${s.changeClass}" data-change="${esc(s.sym)}">${esc(s.change)}</span>
    </div>
  </a>`;
}).join('\n');

// Server-rendered coverage table — the crawlable version of the ticker list.
// The card grid above is also server-rendered, but a card only carries a ticker,
// a name and a quote; this table adds the company sector and moat rating so the
// page reads as a real directory of the coverage universe (was ~269 words of
// chrome, which Google filed under "Crawled — currently not indexed").
const coverageRows = stockListData.slice().sort((a, b) => a.sym.localeCompare(b.sym)).map(s => {
  const moatLabel = s.moatRating === 'Wide' ? 'Wide' : (s.moatRating === 'Narrow' ? 'Narrow' : 'None');
  return `        <tr>
          <td class="cov-ticker"><a href="/stocks/${esc(s.sym.toUpperCase())}/">$${esc(s.sym)}</a></td>
          <td class="cov-name">${esc(s.name)}</td>
          <td class="cov-sector">${esc(s.sector || '—')}</td>
          <td class="cov-price" data-price="${esc(s.sym)}">${esc(s.price)}</td>
          <td class="cov-change ${s.changeClass}" data-change="${esc(s.sym)}">${esc(s.change)}</td>
          <td class="cov-moat ${s.moatClass}">${esc(moatLabel)}</td>
        </tr>`;
}).join('\n');

const coverageTableHtml = `    <section class="stocks-coverage" aria-labelledby="coverageHeading">
      <h2 class="stocks-section-heading" id="coverageHeading">The Signal coverage universe</h2>
      <p class="stocks-section-lede">Every company with a dedicated Signal stock page, ordered by ticker, with the last quoted price, the day's move and our Morningstar-style moat rating. Prices as of <span data-price-asof data-price-asof-prefix="">${esc(priceAsOfLabel || 'last close')}</span>.</p>
      <div class="cov-table-wrap">
        <table class="cov-table">
          <thead>
            <tr>
              <th scope="col">Ticker</th>
              <th scope="col">Company</th>
              <th scope="col">Sector</th>
              <th scope="col">Price</th>
              <th scope="col">Day</th>
              <th scope="col">Moat</th>
            </tr>
          </thead>
          <tbody>
${coverageRows}
          </tbody>
        </table>
      </div>
      <p class="stocks-coverage-note">Moat ratings follow a Morningstar-style scale: <strong>Wide</strong> means the advantage should persist for two decades, <strong>Narrow</strong> for roughly ten years, and <strong>None</strong> means no durable edge today. Quotes refresh during US market hours and settle to the previous close outside them.</p>
    </section>`;

const aboutHtml = `    <section class="stocks-about" aria-labelledby="aboutHeading">
      <h2 class="stocks-section-heading" id="aboutHeading">How to use these pages</h2>
      <p>Each ticker above links to a full company page: the business in plain English, what it sells and to whom, the thesis behind our coverage, revenue and earnings history, valuation context, and the moat work behind the rating. The pages are written for readers who want to understand a business rather than watch a ticker tape, and they are updated when the story changes — after an earnings call, a contract award, a guidance revision or a change in the competitive picture.</p>
      <p>Where the numbers matter, we show them in context: growth against the prior year, margins against the company's own history, and the assumptions behind each rating. We avoid price targets. The Signal publishes analysis of companies and markets; it does not recommend buying or selling any security, and nothing here is personalised investment advice. Do your own work, size positions for your own risk tolerance, and treat every figure on the site as a starting point for your own research.</p>
      <p>Newer to the coverage list? Start with the sector pages — <a href="/sector/ai/">AI</a>, <a href="/sector/cyber/">cyber</a>, <a href="/sector/defense/">defense</a>, <a href="/sector/space/">space</a> and <a href="/sector/mega-cap/">mega-cap</a> — which group the same companies by theme, or open the <a href="/scorecard/">Signal Scorecard</a> to see how our published calls have aged. Reader questions and corrections go to the newsroom; every correction we make is logged on the <a href="/corrections/">corrections page</a>.</p>
    </section>`;

// Build search data as JSON for client-side filtering
const stockListJson = JSON.stringify(stockListData);

const html = `<!DOCTYPE html>
<html lang="en" class="stock-page">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>Stocks — The Signal</title>
  <meta name="description" content="Track all stocks covered by The Signal. Real-time prices, moat ratings, and deep analysis on NVDA, TSLA, AMZN, PLTR, SPCX, RKLB and more.">
  <link rel="stylesheet" href="/css/stock-card.css">
  <link rel="stylesheet" href="/css/nav.css">
  <link rel="canonical" href="https://readthesignal.net/stocks/">
  <meta name="robots" content="max-image-preview:large">
  <script src="/js/nav.js" defer></script>
</head>
<body class="stock-page">

  <!-- ── NAV ── -->
  <nav class="stock-nav">
    <div class="stock-nav-inner">
      <a href="/" class="stock-nav-stocks">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"></line><polyline points="12 19 5 12 12 5"></polyline></svg>
        The Signal
      </a>
      <a href="/" class="stock-nav-logo">
        <span class="logo-text"><span class="logo-the">THE</span> <strong>SIGNAL</strong></span>
      </a>
      <div class="stock-nav-right">
        <button class="theme-toggle" onclick="toggleTheme()" aria-label="Toggle theme">
          <span class="theme-icon">☀️</span>
        </button>
        <button class="nav-btn hamburger-btn" id="hamburgerToggle" aria-label="Menu">
          <span class="hamburger-line"></span>
          <span class="hamburger-line"></span>
          <span class="hamburger-line"></span>
        </button>
      </div>
    </div>
  </nav>

  <!-- Rocket Lab-Style Drawer -->
  <div class="drawer-overlay" id="drawerOverlay"></div>
  <div class="drawer" id="drawer">
    <div class="drawer-header">
      <a href="/" class="drawer-logo">
        <span class="the">THE</span>
        <span class="signal">SIGNAL</span>
      </a>
      <button class="drawer-close" id="drawerClose" aria-label="Close menu">&#10005;</button>
    </div>
    <div class="drawer-body" id="drawerBody">
      <div class="drawer-main" id="drawerMain">
        <a href="javascript:void(0)" class="drawer-link" onclick="openSubDrawer('drawerSubSectors')">SECTORS</a>
        <a href="/stocks/" class="drawer-link">STOCK PAGES</a>
        <a href="/explainers/" class="drawer-link">EXPLAINERS</a>
        <a href="/#scorecard" class="drawer-link">SIGNAL SCORECARD</a>
        <a href="/hive/" class="drawer-link">HIVE</a>
        <a href="/signal-vs-the-street/" class="drawer-link">SIGNAL VS. STREET</a>
        <a href="/insights/" class="drawer-link">TRADER INSIGHTS</a>
        <a href="javascript:void(0)" class="drawer-link" onclick="openSubDrawer('drawerSubAccount')">MY ACCOUNT</a>
        <a href="/pricing/" class="drawer-cta">GET PREMIUM ACCESS</a>
      </div>
      <div class="drawer-sub" id="drawerSubSectors">
        <div class="sub-header" onclick="closeSubDrawer()">
          <span class="sub-back">&#8249;</span>
          <span class="sub-title">SECTORS</span>
        </div>
        <a href="/sector/ai/" class="drawer-link">AI</a>
        <a href="/sector/cyber/" class="drawer-link">CYBER</a>
        <a href="/sector/defense/" class="drawer-link">DEFENSE</a>
        <a href="/sector/space/" class="drawer-link">SPACE</a>
        <a href="/sector/mega-cap/" class="drawer-link">MEGA-CAP</a>
        <a href="/sector/quantum/" class="drawer-link">QUANTUM</a>
        <a href="/sector/fintech/" class="drawer-link">FINTECH</a>
        <a href="/sector/ai-power/" class="drawer-link">AI POWER</a>
        <a href="/sector/etfs/" class="drawer-link">ETFS</a>
      </div>
      <div class="drawer-sub" id="drawerSubAccount">
        <div class="sub-header" onclick="closeSubDrawer()">
          <span class="sub-back">&#8249;</span>
          <span class="sub-title">MY ACCOUNT</span>
        </div>
        <a href="/premium/" class="drawer-link">PREMIUM DASHBOARD</a>
        <a href="/watchlist/" class="drawer-link">MY WATCHLIST</a>
        <a href="/pricing/" class="drawer-link">SIGNAL PREMIUM</a>
      </div>
    </div>
  </div>

  <main class="stock-page-main stocks-index-main">
    <!-- ── HERO ── -->
    <section class="stocks-index-hero">
      <div class="stocks-index-hero-inner">
        <h1 class="stocks-index-title">Stocks</h1>
        <p class="stocks-index-subtitle">Tracked companies on The Signal — real-time prices, moat ratings, and deep analysis.</p>
        <p class="stocks-last-updated">Prices as of <span id="lastUpdatedTime" data-price-asof data-price-asof-prefix="">${esc(priceAsOfLabel || 'last close')}</span></p>
      </div>
    </section>

    <!-- ── SEARCH ── -->
    <div class="stocks-search-wrapper">
      <div class="stocks-search-container">
        <svg class="stocks-search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
        <input type="text" class="stocks-search-input" placeholder="Search by ticker or company..." id="stocksSearch" autocomplete="off">
      </div>
      <div class="stocks-count" id="stocksCount">${symbols.length} stocks</div>
    </div>

    <!-- ── STOCK CARDS GRID ── -->
    <div class="stocks-grid" id="stocksGrid">
      ${cardsHtml}
    </div>

${coverageTableHtml}

${aboutHtml}
  </main>

  <script>
    const stockList = ${stockListJson};

    (function() {
      const saved = localStorage.getItem('stock-theme');
      if (saved === 'light') {
        document.documentElement.classList.add('light');
        var icon = document.querySelector('.theme-icon');
        if (icon) icon.textContent = '🌙';
      }
    })();

    function toggleTheme() {
      const html = document.documentElement;
      html.classList.toggle('light');
      localStorage.setItem('stock-theme', html.classList.contains('light') ? 'light' : 'dark');
      var icon = document.querySelector('.theme-icon');
      if (icon) icon.textContent = html.classList.contains('light') ? '🌙' : '☀️';
    }

    // Search filtering
    const searchInput = document.getElementById('stocksSearch');
    const stocksGrid = document.getElementById('stocksGrid');
    const stocksCount = document.getElementById('stocksCount');
    const allCards = Array.from(stocksGrid.querySelectorAll('.stocks-card'));

    searchInput.addEventListener('input', function() {
      const query = this.value.toLowerCase().trim();
      let visible = 0;

      allCards.forEach((card, i) => {
        const stock = stockList[i];
        if (!stock) return;
        const ticker = stock.sym.toLowerCase();
        const name = stock.name.toLowerCase();
        const match = !query || ticker.includes(query) || name.includes(query);
        card.style.display = match ? '' : 'none';
        if (match) visible++;
      });

      stocksCount.textContent = visible === allCards.length
        ? '${symbols.length} stocks'
        : visible + ' of ${symbols.length} stocks';
    });
  </script>
  <script>
  document.addEventListener('DOMContentLoaded', function(){
    var btn = document.querySelector('.hamburger-btn');
    var drawer = document.getElementById('drawer');
    var overlay = document.getElementById('drawerOverlay');
    var closeBtn = document.getElementById('drawerClose');
    function openDrawer() {
      if(drawer){drawer.classList.add('open');}
      if(overlay){overlay.classList.add('open');}
      document.body.style.overflow = 'hidden';
    }
    function closeDrawer() {
      if(drawer){drawer.classList.remove('open');}
      if(overlay){overlay.classList.remove('open');}
      document.body.style.overflow = '';
    }
    if (btn && drawer && overlay) {
      btn.addEventListener('click', function(){ openDrawer(); });
      overlay.addEventListener('click', function(){ closeDrawer(); });
      if (closeBtn) closeBtn.addEventListener('click', function(){ closeDrawer(); });
      document.addEventListener('keydown', function(e){
        if (e.key === 'Escape' && drawer.classList.contains('open')) closeDrawer();
      });
      drawer.querySelectorAll('a').forEach(function(a){
        a.addEventListener('click', function(){ closeDrawer(); });
      });
    }
  });
  </script>
  <script>
  // Live price updater — fetches from Vercel proxy every 5 min
  (function() {
    var INTERVAL = 300000;
    function formatNum(n) {
      if (n == null || isNaN(n)) return '---';
      return n.toLocaleString('en-US', {minimumFractionDigits:2,maximumFractionDigits:2});
    }
    function updatePrices(prices) {
      document.querySelectorAll('[data-price]').forEach(function(el) {
        var sym = el.getAttribute('data-price');
        if (el.closest('.stocks-card') && el.closest('.stocks-card').querySelector('.private')) return;
        var p = prices[sym];
        if (p && p.price != null) el.textContent = '$' + formatNum(p.price);
      });
      document.querySelectorAll('[data-change]').forEach(function(el) {
        var sym = el.getAttribute('data-change');
        if (el.classList.contains('private')) return;
        var p = prices[sym];
        if (p && p.changePercent != null) {
          var chg = (p.changePercent >= 0 ? '+' : '') + p.changePercent.toFixed(2) + '%';
          el.textContent = chg;
          el.className = el.className.replace(/positive|negative/g,'').trim() + ' ' + (p.changePercent >= 0 ? 'positive' : 'negative');
        }
      });
      // Quote timestamp comes from the snapshot (d.lastUpdated = exchange quote time),
      // never from the browser clock.
      if (window.__priceSnapshotAsOf) {
        var el = document.getElementById('lastUpdatedTime');
        if (el) el.textContent = window.__priceSnapshotAsOf;
      }
    }
    function fetchPrices() {
      fetch('/api/prices/', { cache: 'no-store' }).then(function(r){return r.json()}).then(function(d){
        if (d.lastUpdated) {
          var t = new Date(d.lastUpdated);
          if (!isNaN(t)) {
            window.__priceSnapshotAsOf = t.toLocaleString('en-US', { timeZone: 'America/New_York', month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: '2-digit' }) + ' ET';
          }
        }
        updatePrices(d.prices||d);
      }).catch(function(){});
    }
    fetchPrices();
    setInterval(fetchPrices, INTERVAL);
  })();
  </script>

  <!-- ── FOOTER ── -->
  <style>
    .stocks-last-updated{font-size:13px;color:var(--text-muted);margin-top:8px;letter-spacing:0.3px}
    /* Crawlable coverage table + methodology copy */
    .stocks-coverage,.stocks-about{max-width:1100px;margin:56px auto 0;padding:0 24px}
    .stocks-section-heading{font-size:22px;font-weight:800;letter-spacing:-0.2px;color:var(--text-primary);margin:0 0 10px}
    .stocks-section-lede{font-size:15px;line-height:1.65;color:var(--text-secondary);margin:0 0 20px;max-width:820px}
    .cov-table-wrap{overflow-x:auto;border:1px solid var(--border);border-radius:12px;background:var(--bg-card)}
    .cov-table{width:100%;border-collapse:collapse;font-size:14px;min-width:640px}
    .cov-table th{text-align:left;font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--text-secondary);font-weight:700;padding:12px 16px;border-bottom:1px solid var(--border);white-space:nowrap}
    .cov-table td{padding:12px 16px;border-bottom:1px solid var(--border);color:var(--text-secondary);vertical-align:middle}
    .cov-table tbody tr:last-child td{border-bottom:none}
    .cov-table tbody tr:hover{background:var(--bg-elevated)}
    .cov-ticker a{font-family:'JetBrains Mono',monospace;font-weight:700;color:var(--accent-light,var(--blue));text-decoration:none}
    .cov-ticker a:hover{text-decoration:underline}
    .cov-name{color:var(--text-primary)}
    .cov-price,.cov-change{font-family:'JetBrains Mono',monospace;white-space:nowrap}
    .cov-change.positive{color:var(--green)}
    .cov-change.negative{color:var(--red)}
    .cov-change.private{color:var(--text-muted);font-style:italic;font-family:inherit}
    .cov-moat{font-size:12px;font-weight:700;letter-spacing:0.5px}
    .cov-moat.wide{color:var(--green)}
    .cov-moat.narrow{color:var(--blue)}
    .cov-moat.none{color:var(--text-secondary);font-weight:500}
    .stocks-coverage-note{font-size:13px;line-height:1.6;color:var(--text-secondary);margin:14px 0 0;max-width:820px}
    .stocks-about{margin-bottom:8px}
    .stocks-about p{font-size:15px;line-height:1.75;color:var(--text-secondary);margin:0 0 14px;max-width:820px}
    .stocks-about a{color:var(--accent-light,var(--blue));text-decoration:none}
    .stocks-about a:hover{text-decoration:underline}
    @media (max-width:720px){.stocks-coverage,.stocks-about{margin-top:40px;padding:0 16px}.cov-table th,.cov-table td{padding:10px 12px}}
    .stocks-card-change.private{color:var(--text-muted);font-style:italic;font-size:12px}
    .stocks-card-price{white-space:nowrap}
    .stock-footer{border-top:1px solid var(--border);padding:48px 24px 32px;margin-top:48px}
    .stock-footer-inner{max-width:1200px;margin:0 auto}
    .stock-footer-grid{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:40px;margin-bottom:32px}
    .stock-footer-brand-col{}
    .stock-footer-brand{display:flex;align-items:center;gap:8px;font-size:15px;letter-spacing:1px;color:var(--text-secondary);font-family:'Anton','Impact',sans-serif;margin-bottom:12px}
    .stock-footer-brand strong{background:var(--accent-gradient);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;font-family:'Anton','Impact',sans-serif}
    .stock-footer-logo{width:28px;height:28px;border-radius:4px;object-fit:contain}
    .stock-footer-brand-col p{color:var(--text-muted);font-size:13px;line-height:1.6;margin:0 0 16px}
    .stock-footer-social a{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:50%;background:var(--bg-elevated);color:var(--text-secondary);text-decoration:none;font-size:14px;transition:all .2s}
    .stock-footer-social a:hover{background:var(--blue);color:#fff}
    .stock-footer-col h4{font-size:11px;text-transform:uppercase;letter-spacing:1.5px;color:var(--text-muted);margin:0 0 12px;font-weight:600}
    .stock-footer-col a{display:block;color:var(--text-secondary);text-decoration:none;font-size:13px;padding:4px 0;transition:color .2s}
    .stock-footer-col a:hover{color:var(--blue)}
    .stock-footer-bottom{border-top:1px solid var(--border);padding-top:20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}
    .stock-footer-tag{color:var(--text-muted);font-size:12px}
    .stock-footer-copy{color:var(--text-muted);font-size:11px}
    @media(max-width:768px){.stock-footer-grid{grid-template-columns:1fr 1fr;gap:24px}.stock-footer-brand-col{grid-column:span 2}}
    @media(max-width:480px){.stock-footer-grid{grid-template-columns:1fr}.stock-footer-brand-col{grid-column:span 1}}
  </style>
  <footer class="stock-footer">
    <div class="stock-footer-inner">
      <div class="stock-footer-grid">
        <div class="stock-footer-brand-col">
          <div class="stock-footer-brand"><img src="/img/logo-hex.jpg" alt="The Signal" class="stock-footer-logo"> THE <strong>SIGNAL</strong></div>
          <p>Market intelligence for AI, defense, space, and cybersecurity stocks. Data-driven analysis that moves before the headlines.</p>
          <div class="stock-footer-social">
            <a href="https://x.com/ReadTheSignal21" target="_blank" rel="noopener" aria-label="X / Twitter">𝕏</a>
          </div>
        </div>
        <div class="stock-footer-col">
          <h4>Sectors</h4>
          <a href="/sector/ai/">AI</a>
          <a href="/sector/defense/">Defense</a>
          <a href="/sector/cyber/">Cyber</a>
          <a href="/sector/space/">Space</a>
          <a href="/sector/mega-cap/">Mega-Cap</a>
          <a href="/sector/ai-power/">AI Power</a>
        </div>
        <div class="stock-footer-col">
          <h4>Features</h4>
          <a href="/stocks/">Stock Pages</a>
          <a href="/about/">About</a>
        </div>
        <div class="stock-footer-col">
          <h4>More</h4>
          <a href="/about/">Contact Us</a>
          <a href="/">Home</a>
        </div>
      </div>
      <div class="stock-footer-bottom">
        <div class="stock-footer-tag">Charles Osi · readthesignal.net</div>
        <div class="stock-footer-copy">© 2026 The Signal — Market Intelligence. Data from public sources. Not investment advice.</div>
      </div>
    </div>
  </footer>

</body>
</html>`;

// Write output
const outDir = path.join(DIST, 'stocks');
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, 'index.html'), html);
console.log(`  ✅ /stocks/index.html — ${symbols.length} stocks, ${Buffer.byteLength(html)} bytes`);
