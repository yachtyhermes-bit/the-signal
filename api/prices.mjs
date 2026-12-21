// Price API — Vercel serverless function
//
// ONE FEED: data/prices.json is the single price snapshot for the whole site.
// scripts/fetch-prices.js (Yahoo Finance) writes it; build.js renders every
// server-side widget from it and copies the exact same file to /data/prices.json;
// this endpoint serves that SAME file, so the HTML, the client-side updater and
// the Hive/watchlist/chart code all show identical price/change per symbol.
//
// It does NOT call Yahoo directly anymore. The old version fetched 60 tickers per
// request and derived price/previousClose independently of data/prices.json, which
// is how /stocks/ and the homepage could disagree for the same symbol.
//
// GET /api/prices/                → { prices: {SYM: quote}, lastUpdated, asOf, count }
// GET /api/prices/?ticker=NVDA    → { ticker, price, prevClose, change, changePercent, lastUpdated }
//
// Every quote carries the exchange quote time (marketTime, e.g. Fri 16:00 ET) so the
// UI can print an honest "Prices as of ..." instead of the cron/fetch clock.

const SNAPSHOT_URL = process.env.PRICE_SNAPSHOT_URL || 'https://readthesignal.net/data/prices.json';
const GITHUB_FALLBACK = 'https://raw.githubusercontent.com/yachtyhermes-bit/the-signal/main/data/prices.json';

let cache = null;          // { prices, lastUpdated, fetchedAt }
const CACHE_TTL = 60000;    // 60s — matches the response Cache-Control

function normalizePrices(raw) {
  // Accept both the flat price map ({NVDA: {...}}) and a wrapped {prices:{...}}.
  if (raw && raw.prices && typeof raw.prices === 'object') return raw.prices;
  return raw && typeof raw === 'object' ? raw : {};
}

function snapshotMeta(prices) {
  // Latest QUOTE time (marketTime) across the snapshot; falls back to lastUpdated
  // only when no quote carries a marketTime (older snapshots).
  let quoteBest = null, fetchBest = null;
  for (const sym of Object.keys(prices)) {
    const q = prices[sym] || {};
    const mt = q.marketTime ? Date.parse(q.marketTime) : NaN;
    const lu = q.lastUpdated ? Date.parse(q.lastUpdated) : NaN;
    if (isFinite(mt) && (!quoteBest || mt > quoteBest)) quoteBest = mt;
    if (isFinite(lu) && (!fetchBest || lu > fetchBest)) fetchBest = lu;
  }
  const t = quoteBest || fetchBest;
  return {
    lastUpdated: t ? new Date(t).toISOString() : null,
    lastFetched: fetchBest ? new Date(fetchBest).toISOString() : null,
  };
}

async function loadSnapshot() {
  if (cache && Date.now() - cache.fetchedAt < CACHE_TTL) return cache;
  for (const url of [SNAPSHOT_URL, GITHUB_FALLBACK]) {
    try {
      const sep = url.includes('?') ? '&' : '?';
      const res = await fetch(`${url}${sep}t=${Date.now()}`, {
        signal: AbortSignal.timeout(8000),
        headers: { 'Cache-Control': 'no-cache' },
      });
      if (!res.ok) continue;
      const raw = await res.json();
      const prices = normalizePrices(raw);
      if (Object.keys(prices).length === 0) continue;
      const meta = snapshotMeta(prices);
      cache = { prices, ...meta, fetchedAt: Date.now() };
      return cache;
    } catch { /* try next source */ }
  }
  return cache; // serve last good snapshot if every source is unreachable
}

// Public quote shape — identical fields whether it comes from the batch or the
// single-ticker branch, so every consumer reads the same numbers.
function shapeQuote(sym, q) {
  const price = q.price != null ? q.price : null;
  const prevClose = q.previousClose != null ? q.previousClose : (q.prevClose != null ? q.prevClose : null);
  const change = q.change != null ? q.change : (price != null && prevClose != null ? price - prevClose : null);
  const changePercent = q.changePercent != null
    ? q.changePercent
    : (price != null && prevClose ? ((price - prevClose) / prevClose) * 100 : null);
  return {
    ticker: sym,
    name: q.name || sym,
    price,
    prevClose,
    previousClose: prevClose,
    change,
    changePercent,
    marketTime: q.marketTime || null,
    lastUpdated: q.lastUpdated || null,
  };
}

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  res.setHeader('Cache-Control', 'public, max-age=60, s-maxage=60, stale-while-revalidate=120');

  if (req.method === 'OPTIONS') return res.status(200).end();
  if (req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });

  try {
    const snap = await loadSnapshot();
    if (!snap || Object.keys(snap.prices).length === 0) {
      return res.status(503).json({ error: 'Price snapshot unavailable' });
    }

    const single = req.query && req.query.ticker;
    if (single) {
      const ticker = String(single).toUpperCase();
      const q = snap.prices[ticker];
      if (!q) return res.status(404).json({ error: 'Ticker not in coverage universe' });
      return res.status(200).json(shapeQuote(ticker, q));
    }

    const prices = {};
    for (const sym of Object.keys(snap.prices)) prices[sym] = shapeQuote(sym, snap.prices[sym]);

    return res.status(200).json({
      prices,
      lastUpdated: snap.lastUpdated,
      lastFetched: snap.lastFetched,
      count: Object.keys(prices).length,
    });
  } catch (error) {
    console.error('Price API error:', error.message);
    return res.status(500).json({ error: 'Failed to load prices' });
  }
}
