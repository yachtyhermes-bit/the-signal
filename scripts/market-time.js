// Shared "Prices as of ..." formatter for the single canonical price snapshot.
//
// ONE feed rule: data/prices.json (written by scripts/fetch-prices.js) is the only
// price source. Every renderer — homepage ticker tape, Trending, Signal Highlights,
// /stocks/, /stocks/<T>/, article stat tables — reads it and prints the quote time
// from the SAME snapshot, so the timestamp never disagrees with the numbers.
//
// The quote time is Yahoo's regularMarketTime (marketTime), not the fetch time:
// on a weekend/pre-open the fetch clock says "now" while the price is Friday's close.
const fs = require('fs');
const path = require('path');

function loadPrices(pricesPath) {
  const p = pricesPath || path.join(__dirname, '..', 'data', 'prices.json');
  try {
    return JSON.parse(fs.readFileSync(p, 'utf8'));
  } catch (e) {
    return {};
  }
}

// Latest QUOTE time across the snapshot (ISO string). Uses marketTime (exchange clock)
// only — lastUpdated is when the cron ran, so mixing it in would print the 6:00 AM fetch
// time for a Friday close. Falls back to lastUpdated only if no quote has a marketTime.
function snapshotTime(prices) {
  let best = null, bestFetch = null;
  for (const sym of Object.keys(prices || {})) {
    const q = prices[sym] || {};
    for (const [t, isQuote] of [[q.marketTime, true], [q.lastUpdated, false]]) {
      if (!t) continue;
      const ms = Date.parse(t);
      if (!isFinite(ms)) continue;
      if (isQuote) { if (!best || ms > Date.parse(best)) best = new Date(ms).toISOString(); }
      else if (!bestFetch || ms > Date.parse(bestFetch)) bestFetch = new Date(ms).toISOString();
    }
  }
  return best || bestFetch;
}

// "Dec 18, 2026, 4:00 PM ET" — exchange clock, not the reader's clock.
function formatAsOf(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (isNaN(d.getTime())) return '';
  try {
    const parts = new Intl.DateTimeFormat('en-US', {
      timeZone: 'America/New_York',
      year: 'numeric', month: 'short', day: 'numeric',
      hour: 'numeric', minute: '2-digit', hour12: true,
    }).formatToParts(d).reduce((acc, p) => { acc[p.type] = p.value; return acc; }, {});
    return `${parts.month} ${parts.day}, ${parts.year}, ${parts.hour}:${parts.minute} ${parts.dayPeriod} ET`;
  } catch (e) {
    return d.toISOString().slice(0, 16).replace('T', ' ') + ' UTC';
  }
}

// Render-ready helper: { iso, label } for the snapshot.
function priceAsOf(prices) {
  const iso = snapshotTime(prices);
  return { iso, label: formatAsOf(iso) };
}

function fmtPrice(v) {
  return v == null || isNaN(v) ? '—' : '$' + Number(v).toFixed(2);
}

function fmtChange(v) {
  return v == null || isNaN(v) ? '—' : (v >= 0 ? '+' : '') + Number(v).toFixed(2) + '%';
}

module.exports = { loadPrices, snapshotTime, formatAsOf, priceAsOf, fmtPrice, fmtChange };
