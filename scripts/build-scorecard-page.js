#!/usr/bin/env node
// Builds the standalone /scorecard/ page.
//
// /scorecard/ used to 404: the Scorecard only existed as the homepage #scorecard
// section (data/scorecard.json → scripts/inject-scorecard.py → _backup_dist/index.html).
// This script reuses that exact rendered section (same data, same design, same CSS) and
// wraps it in a real indexable page: own <title>/description/canonical, an <h1>, nav,
// footer, methodology copy and internal links. Run by build.js after the homepage is built.

const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const DST = path.join(ROOT, 'dist');
const DATA = path.join(ROOT, 'data', 'scorecard.json');
const SITE = 'https://readthesignal.net';

function sliceBalancedSection(html, startMarker) {
  const start = html.indexOf(startMarker);
  if (start === -1) return null;
  // Walk forward counting <section> / </section>
  const re = /<(\/?)section\b[^>]*>/gi;
  re.lastIndex = start + startMarker.length;
  let depth = 1, m, end = -1;
  while ((m = re.exec(html))) {
    depth += m[1] ? -1 : 1;
    if (depth === 0) { end = m.index + m[0].length; break; }
  }
  return end === -1 ? null : html.slice(start, end);
}

function escapeHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function main() {
  const indexPath = path.join(DST, 'index.html');
  if (!fs.existsSync(indexPath)) {
    console.log('  ⚠️  /scorecard/: dist/index.html missing — skipped');
    return;
  }
  if (!fs.existsSync(DATA)) {
    console.log('  ⚠️  /scorecard/: data/scorecard.json missing — skipped');
    return;
  }
  const indexHtml = fs.readFileSync(indexPath, 'utf8');
  const rows = JSON.parse(fs.readFileSync(DATA, 'utf8'));

  let section = sliceBalancedSection(indexHtml, '<section class="scorecard-section" id="scorecard">');
  if (!section) {
    console.log('  ⚠️  /scorecard/: scorecard section not found in homepage — skipped');
    return;
  }

  // Standalone page needs one H1: promote the section's title.
  section = section.replace('<h2 class="scorecard-title">', '<h1 class="scorecard-title">')
                   .replace(/<\/h2>(\s*<\/div>\s*<p class="scorecard-subtitle">)/, '</h1>$1');
  // The section is no longer an anchor target on this page.
  section = section.replace(' id="scorecard"', '');
  // Self-link is pointless here.
  section = section.replace(/<a class="scorecard-view-all"[^>]*>[\s\S]*?<\/a>/, '');

  // Intro paragraph under the subtitle (SEO + orientation)
  section = section.replace(
    /(<p class="scorecard-subtitle">[\s\S]*?<\/p>)/,
    '$1' +
    '<p class="scorecard-page-intro">Every stock on The Signal coverage list, scored on revenue growth, ' +
    'profitability, valuation and analyst price targets. Each score is researched with AI and reviewed by ' +
    'a human before it ships &mdash; the same numbers that drive our <a href="/stocks/">stock reports</a>.</p>'
  );

  // Nav + drawer + footer come from the built homepage so they can never drift.
  const navStart = indexHtml.indexOf('<nav');
  const navEnd = indexHtml.indexOf('</nav>');
  const nav = navStart !== -1 && navEnd !== -1 ? indexHtml.slice(navStart, navEnd + '</nav>'.length) : '';

  const drawerStart = indexHtml.indexOf('<div class="drawer-overlay"');
  const drawerEnd = indexHtml.indexOf('<!-- Search Overlay -->');
  const drawer = drawerStart !== -1 && drawerEnd > drawerStart ? indexHtml.slice(drawerStart, drawerEnd) : '';

  const footerStart = indexHtml.indexOf('<footer');
  const footerEnd = indexHtml.indexOf('</footer>');
  const footer = footerStart !== -1 && footerEnd !== -1 ? indexHtml.slice(footerStart, footerEnd + '</footer>'.length) : '';

  // Date the panel was last refreshed (refresh-scorecard.py rewrites the JSON).
  let updatedLabel = '';
  try {
    updatedLabel = new Date(fs.statSync(DATA).mtime).toLocaleDateString('en-US', {
      month: 'long', day: 'numeric', year: 'numeric', timeZone: 'America/New_York',
    });
  } catch (e) { /* optional */ }

  const tickers = rows.map(r => r.ticker).filter(Boolean).join(', ');
  const title = 'Signal Scorecard — Stock Ratings & Fundamentals | The Signal';
  const description = `The Signal Scorecard rates ${rows.length} coverage stocks (${tickers}) on growth, valuation and analyst upside. Live panel: signal scores, key TTM metrics and price targets.`;

  const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#08080e">
  <title>${escapeHtml(title)}</title>
  <meta name="description" content="${escapeHtml(description)}">
  <meta name="robots" content="max-image-preview:large">
  <link rel="canonical" href="${SITE}/scorecard/">
  <meta property="og:title" content="${escapeHtml(title)}">
  <meta property="og:description" content="${escapeHtml(description)}">
  <meta property="og:url" content="${SITE}/scorecard/">
  <meta property="og:type" content="website">
  <meta property="og:image" content="${SITE}/img/logo-hex.jpg">
  <link rel="icon" type="image/x-icon" href="/favicon.ico">
  <link rel="apple-touch-icon" sizes="180x180" href="/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;700&family=Oxanium:wght@400;500;600;700&family=Barlow+Condensed:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/css/main.css?v=33">
  <link rel="stylesheet" href="/css/nav.css?v=5">
  <script src="/js/search.js" defer></script>
  <script src="/js/auth.js?v=2" defer></script>
  <script src="/js/theme.js?v=2" defer></script>
  <script src="/js/nav.js?v=3" defer></script>
</head>
<body>
  ${nav}
  ${drawer}
  <main class="main scorecard-page">
    ${section}
    <section class="scorecard-page-notes">
      <h2>How the Signal Score works</h2>
      <p>The score blends four inputs from public filings and market data: revenue growth, profitability (net income and margins), valuation (P/E and price/sales) and the gap between the share price and the consensus analyst price target. A higher score means more of those inputs line up in the same direction &mdash; it is a research summary, not a price prediction.</p>
      <p>The panel is refreshed by our data pipeline from public sources (company filings, Yahoo Finance, FMP estimates) and reviewed by a human editor. Scores are published so readers can hold our views to account: see <a href="/signal-vs-the-street/">Signal vs. the Street</a> for performance against benchmarks and <a href="/stocks/">the stock pages</a> for the underlying data.</p>
      <p>Nothing here is investment advice. Do your own work, or read our <a href="/disclaimer/">disclaimer</a>.</p>
    </section>
  </main>
  ${footer}
  <script>
  document.addEventListener('DOMContentLoaded', function(){
    var btn = document.getElementById('hamburgerToggle');
    var drawer = document.getElementById('drawer');
    var overlay = document.getElementById('drawerOverlay');
    var closeBtn = document.getElementById('drawerClose');
    function openDrawer(){ if(drawer){drawer.classList.add('open');} if(overlay){overlay.classList.add('open');} document.body.style.overflow='hidden'; }
    function closeDrawer(){ if(drawer){drawer.classList.remove('open');} if(overlay){overlay.classList.remove('open');} document.body.style.overflow=''; }
    if (btn && drawer && overlay) {
      btn.addEventListener('click', openDrawer);
      overlay.addEventListener('click', closeDrawer);
      if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
      document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && drawer.classList.contains('open')) closeDrawer(); });
      drawer.querySelectorAll('a').forEach(function(a){ a.addEventListener('click', closeDrawer); });
    }
  });
  </script>
</body>
</html>
`;

  const outDir = path.join(DST, 'scorecard');
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, 'index.html'), html);
  console.log(`  ✅ /scorecard/index.html — ${rows.length} cards, ${Buffer.byteLength(html)} bytes${updatedLabel ? ' (panel ' + updatedLabel + ')' : ''}`);
}

main();
