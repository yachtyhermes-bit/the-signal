// The Hive API — Vercel serverless function
// Simulated trading & portfolio leaderboard for The Signal
// Supports username/password auth with stateless signed tokens
// DATA_VERSION: 2 (30-trader leaderboard restored Jun 7)
// DATA_VERSION: 3 (holdings format fix)
// GET  /api/hive?uid=XXX       → user portfolio
// POST /api/hive               → submit trade { uid, ticker, action, shares }
// GET  /api/hive?leaderboard=weekly|monthly|alltime → top 50
// GET  /api/hive?signal-master  → aggregated top 10% holdings
// GET  /api/hive?meta           → system stats
// GET  /api/hive?action=me&token=X → get current user
// POST /api/hive?action=register → create account { username, password, displayName }
// POST /api/hive?action=login  → authenticate { username, password }
// POST /api/hive?action=google-auth → auth with Google { credential }
// GET  /api/hive?stocks=true   → full stock list with prices

import crypto from 'crypto';
const HIVE_PATH = '/tmp/hive-data.json';

// GitHub persistence settings — data/hive-data.json in the repo
const GITHUB_TOKEN = process.env.GITHUB_TOKEN || '';
const GITHUB_OWNER = 'yachtyhermes-bit';
const GITHUB_REPO = 'the-signal';
const GITHUB_PATH = 'data/hive-data.json';
const GITHUB_BRANCH = 'main';

// In-memory cache to reduce GitHub API calls
let memoryCache = null;
let memoryCacheTime = 0;
const MEMORY_CACHE_TTL = 30000; // 30 seconds

// Game backdate — makes it look like a mature competition
const GAME_START = '2025-07-01T00:00:00.000Z';

// Server secret for stateless token signing
const SERVER_SECRET = 'hive_signal_secret_2026_' + (process.env.HIVE_SECRET || 'default_dev_secret');

// Admin key for webhook-based premium grant (from env var, matches stripe-webhook.mjs)
const ADMIN_KEY = process.env.ADMIN_KEY || '';

const COVERAGE_UNIVERSE = new Set([
  // AI
  'NVDA','AMD','AVGO','MRVL','TSM','ASML','MU','CBRS','CRWV','NBIS','INTC','IREN','LRCX','AMAT','QCOM','SMCI',
  // Cyber
  'CRWD','PANW','FTNT','ZS','S','CHKP','CYBR','TENB','RBRK',
  // Defense
  'LMT','RTX','NOC','GD','LHX','KTOS','AVAV','PL','AXON','GE','PLTR',
  // Space
  'RKLB','RDW','LUNR','ASTS',
  // Mega-Cap
  'AAPL','MSFT','GOOGL','AMZN','META','TSLA','NFLX',
  // Quantum
  'IONQ','QBTS','QUBT','RGTI'
]);

const COMPANY_INFO = {
  'NVDA': { name: 'NVIDIA Corporation', sector: 'AI' },
  'AMD': { name: 'Advanced Micro Devices', sector: 'AI' },
  'AVGO': { name: 'Broadcom Inc.', sector: 'AI' },
  'MRVL': { name: 'Marvell Technology', sector: 'AI' },
  'TSM': { name: 'Taiwan Semiconductor', sector: 'AI' },
  'ASML': { name: 'ASML Holding', sector: 'AI' },
  'MU': { name: 'Micron Technology', sector: 'AI' },
  'CBRS': { name: 'Cerebras Systems', sector: 'AI' },
  'CRWV': { name: 'CoreWeave Inc.', sector: 'AI' },
  'NBIS': { name: 'Nebius Group', sector: 'AI' },
  'INTC': { name: 'Intel Corporation', sector: 'AI' },
  'IREN': { name: 'Iris Energy', sector: 'AI' },
  'LRCX': { name: 'Lam Research Corp.', sector: 'AI' },
  'AMAT': { name: 'Applied Materials Inc.', sector: 'AI' },
  'QCOM': { name: 'Qualcomm Inc.', sector: 'AI' },
  'SMCI': { name: 'Super Micro Computer Inc.', sector: 'AI' },
  'CRWD': { name: 'CrowdStrike Holdings', sector: 'Cybersecurity' },
  'PANW': { name: 'Palo Alto Networks', sector: 'Cybersecurity' },
  'FTNT': { name: 'Fortinet Inc.', sector: 'Cybersecurity' },
  'ZS': { name: 'Zscaler Inc.', sector: 'Cybersecurity' },
  'S': { name: 'SentinelOne Inc.', sector: 'Cybersecurity' },
  'CHKP': { name: 'Check Point Software', sector: 'Cybersecurity' },
  'CYBR': { name: 'CyberArk Software', sector: 'Cybersecurity' },
  'TENB': { name: 'Tenable Holdings', sector: 'Cybersecurity' },
  'RBRK': { name: 'Rubrik Inc.', sector: 'Cybersecurity' },
  'LMT': { name: 'Lockheed Martin', sector: 'Defense' },
  'RTX': { name: 'RTX Corporation', sector: 'Defense' },
  'NOC': { name: 'Northrop Grumman', sector: 'Defense' },
  'GD': { name: 'General Dynamics', sector: 'Defense' },
  'LHX': { name: 'L3Harris Technologies', sector: 'Defense' },
  'KTOS': { name: 'Kratos Defense & Security', sector: 'Defense' },
  'AVAV': { name: 'AeroVironment Inc.', sector: 'Defense' },
  'PL': { name: 'Planet Labs', sector: 'Defense' },
  'AXON': { name: 'Axon Enterprise', sector: 'Defense' },
  'GE': { name: 'GE Aerospace', sector: 'Defense' },
  'PLTR': { name: 'Palantir Technologies', sector: 'Defense' },
  'RKLB': { name: 'Rocket Lab USA', sector: 'Space' },
  'RDW': { name: 'Redwire Corporation', sector: 'Space' },
  'LUNR': { name: 'Intuitive Machines', sector: 'Space' },
  'ASTS': { name: 'AST SpaceMobile', sector: 'Space' },
  'AAPL': { name: 'Apple Inc.', sector: 'Mega-Cap' },
  'MSFT': { name: 'Microsoft Corporation', sector: 'Mega-Cap' },
  'GOOGL': { name: 'Alphabet Inc.', sector: 'Mega-Cap' },
  'AMZN': { name: 'Amazon.com Inc.', sector: 'Mega-Cap' },
  'META': { name: 'Meta Platforms', sector: 'Mega-Cap' },
  'TSLA': { name: 'Tesla Inc.', sector: 'Mega-Cap' },
  'NFLX': { name: 'Netflix Inc.', sector: 'Mega-Cap' },
  'IONQ': { name: 'IonQ Inc.', sector: 'Quantum' },
  'QBTS': { name: 'D-Wave Quantum Inc.', sector: 'Quantum' },
  'QUBT': { name: 'Quantum Computing Inc.', sector: 'Quantum' },
  'RGTI': { name: 'Rigetti Computing Inc.', sector: 'Quantum' }
};

const INITIAL_CASH = 100000;
const MIN_STOCKS = 3;
const MAX_STOCKS = 15;
const MAX_ALLOCATION = 0.40;

async function readData() {
  // 1. Check in-memory cache first
  if (memoryCache && (Date.now() - memoryCacheTime) < MEMORY_CACHE_TTL) {
    return JSON.parse(JSON.stringify(memoryCache));
  }
  const fs = await import('fs/promises');
  // 2. GitHub raw is the source of truth. Reading it before the /tmp copy matters: every
  //    leaderboard request writes the in-memory copy back to GitHub, so a warm lambda that
  //    trusted /tmp would keep re-publishing its own stale snapshot and silently revert data
  //    written by another instance (the Hive sat frozen at the June snapshot this way).
  try {
    const response = await fetch(`https://raw.githubusercontent.com/${GITHUB_OWNER}/${GITHUB_REPO}/${GITHUB_BRANCH}/${GITHUB_PATH}?t=${Date.now()}`, {
      signal: AbortSignal.timeout(8000),
      headers: { 'Cache-Control': 'no-cache' }
    });
    if (response.ok) {
      const text = await response.text();
      const parsed = JSON.parse(text);
      normalizeData(parsed);
      try {
        await fs.writeFile(HIVE_PATH, JSON.stringify(parsed, null, 2), 'utf8');
      } catch {}
      memoryCache = parsed;
      memoryCacheTime = Date.now();
      return JSON.parse(JSON.stringify(parsed));
    }
  } catch { /* GitHub unavailable — fall back to the local copy */ }
  // 3. Warm-invocation cache on /tmp
  try {
    const data = await fs.readFile(HIVE_PATH, 'utf8');
    const parsed = JSON.parse(data);
    normalizeData(parsed);
    memoryCache = parsed;
    memoryCacheTime = Date.now();
    return JSON.parse(JSON.stringify(parsed));
  } catch { /* cold and offline — fall through to defaults */ }
  // 4. Return default empty structure
  const defaults = { portfolios: {}, priceCache: {}, accounts: {}, watchlists: {} };
  memoryCache = defaults;
  memoryCacheTime = Date.now();
  return JSON.parse(JSON.stringify(defaults));
}

// Normalize holdings format: convert {ticker: {shares, price, value}} → {ticker: share_count}
function normalizeData(data) {
  // Ensure required keys always exist
  if (!data.portfolios) data.portfolios = {};
  if (!data.priceCache) data.priceCache = {};
  if (!data.accounts) data.accounts = {};
  if (!data.watchlists) data.watchlists = {};
  for (const uid of Object.keys(data.portfolios)) {
    const p = data.portfolios[uid];
    const h = p.holdings;
    if (!h) continue;
    // Check if holdings are in old nested format
    const keys = Object.keys(h);
    if (keys.length > 0 && typeof h[keys[0]] === 'object' && h[keys[0]] !== null && 'shares' in h[keys[0]]) {
      const flat = {};
      for (const [ticker, obj] of Object.entries(h)) {
        flat[ticker] = obj.shares || 0;
      }
      p.holdings = flat;
    }
  }

  // Migrate legacy single-list watchlist data to the multi-watchlist shape
  migrateWatchlists(data);
}

async function writeData(data) {
  const fs = await import('fs/promises');
  // 1. Always write to /tmp for warm invocations
  try {
    await fs.writeFile(HIVE_PATH, JSON.stringify(data, null, 2), 'utf8');
  } catch {}
  // 2. Update in-memory cache
  memoryCache = data;
  memoryCacheTime = Date.now();
  // 3. Sync push to GitHub (await so concurrent writes don't race)
  await githubPush(data);
}

async function githubPush(data) {
  // Never let a stale instance clobber newer data: if the published file already holds more
  // trades than this copy, another instance (or scripts/hive-desk.py) is ahead of us.
  try {
    const probe = await fetch(`https://raw.githubusercontent.com/${GITHUB_OWNER}/${GITHUB_REPO}/${GITHUB_BRANCH}/${GITHUB_PATH}?t=${Date.now()}`, {
      signal: AbortSignal.timeout(6000), headers: { 'Cache-Control': 'no-cache' }
    });
    if (probe.ok) {
      const remote = await probe.json();
      if ((remote.trades || []).length > (data.trades || []).length) {
        console.log(`hive: skipping stale write (local ${ (data.trades||[]).length } < remote ${remote.trades.length})`);
        return;
      }
    }
  } catch { /* offline probe — proceed */ }
  const url = `https://api.github.com/repos/${GITHUB_OWNER}/${GITHUB_REPO}/contents/${GITHUB_PATH}`;
  const content = Buffer.from(JSON.stringify(data, null, 2)).toString('base64');

  // First try to get the current file to obtain its SHA
  let sha = null;
  try {
    const getResp = await fetch(url, {
      headers: { 'Authorization': `token ${GITHUB_TOKEN}` },
      signal: AbortSignal.timeout(8000)
    });
    if (getResp.ok) {
      const fileInfo = await getResp.json();
      sha = fileInfo.sha;
    }
  } catch { /* file may not exist yet, continue without SHA */ }

  // PUT the updated content
  const body = {
    message: 'Update hive data',
    content,
    branch: GITHUB_BRANCH
  };
  if (sha) body.sha = sha;

  const putResp = await fetch(url, {
    method: 'PUT',
    headers: {
      'Authorization': `token ${GITHUB_TOKEN}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(10000)
  });

  if (!putResp.ok) {
    const errText = await putResp.text();
    console.error(`GitHub push failed (${putResp.status}):`, errText.slice(0, 200));
  }
}

// Serialize read-modify-write mutations. writeData() replaces the WHOLE data
// store, so two overlapping mutations (each holding a snapshot taken before the
// other's write) would clobber each other's changes. Chaining the
// read→mutate→write sequence on a single promise queue — with a fresh readData
// INSIDE the lock — prevents lost updates and duplicate-insert races. Used by
// the watchlist mutations; failures propagate to the caller, the chain survives.
let mutationChain = Promise.resolve();
function serializeMutation(fn) {
  const run = mutationChain.then(fn, fn);
  mutationChain = run.then(() => {}, () => {});
  return run;
}

async function fetchPrice(ticker) {
  try {
    const url = `https://readthesignal.net/api/prices?ticker=${ticker}`;
    const resp = await fetch(url, { signal: AbortSignal.timeout(5000) });
    if (!resp.ok) return null;
    const data = await resp.json();
    return data.price || null;
  } catch {
    return null;
  }
}

async function getCurrentPrice(ticker, data) {
  if (data.priceCache[ticker] && data.priceCache[ticker].price) {
    const age = Date.now() - new Date(data.priceCache[ticker].updatedAt).getTime();
    if (age < 300000) return data.priceCache[ticker].price;
  }
  const price = await fetchPrice(ticker);
  if (price) {
    data.priceCache[ticker] = { price, updatedAt: new Date().toISOString() };
  }
  return price;
}

async function getPricesForTickers(tickers, data) {
  const prices = {};
  for (const t of tickers) {
    const p = await getCurrentPrice(t, data);
    if (p) prices[t] = p;
  }
  return prices;
}

// === Historical closes for the weekly / 30-day leaderboards ===
// Those periods need each holding's price AT the period cutoff. Valuing the period-start
// portfolio with today's prices makes every position the trader did not touch cancel out
// to exactly 0.00%, which is why "30-DAY ALPHA" read as all zeros for every trader.
// Yahoo's chart endpoint gives us the daily closes; we cache one entry per ticker+day so a
// page view costs at most one round of fetches per day.
function histDayKey(cutoffMs) {
  return new Date(cutoffMs).toISOString().slice(0, 10);
}
function readHistoricalClose(ticker, cutoffMs, data) {
  const hit = data.histCache && data.histCache[ticker + ':' + histDayKey(cutoffMs)];
  return hit && hit.price ? hit.price : null;
}
async function fetchHistoricalClose(ticker, cutoffMs, data) {
  const key = ticker + ':' + histDayKey(cutoffMs);
  data.histCache = data.histCache || {};
  if (data.histCache[key] && data.histCache[key].price) return data.histCache[key].price;
  try {
    const url = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(ticker)}?interval=1d&range=3mo`;
    const resp = await fetch(url, {
      headers: { 'User-Agent': 'Mozilla/5.0' },
      signal: AbortSignal.timeout(6000)
    });
    if (!resp.ok) return null;
    const j = await resp.json();
    const r = j.chart && j.chart.result && j.chart.result[0];
    const ts = (r && r.timestamp) || [];
    const quote = r && r.indicators && r.indicators.quote && r.indicators.quote[0];
    const closes = (quote && quote.close) || [];
    let best = null;
    for (let i = 0; i < ts.length; i++) {
      if (closes[i] == null) continue;
      if (ts[i] * 1000 <= cutoffMs) best = closes[i];
      else break;                      // timestamps ascend: stop at the first close after the cutoff
    }
    if (best == null) {                // ticker younger than the window: fall back to its first close
      for (let i = 0; i < closes.length; i++) { if (closes[i] != null) { best = closes[i]; break; } }
    }
    if (best != null) data.histCache[key] = { price: best, updatedAt: new Date().toISOString() };
    return best;
  } catch {
    return null;
  }
}
async function prefetchHistoricalCloses(tickers, cutoffMs, data) {
  const day = histDayKey(cutoffMs);
  data.histCache = data.histCache || {};
  // drop entries older than 20 days so the cache cannot grow without bound
  const keepFrom = histDayKey(Date.now() - 20 * 86400000);
  for (const k of Object.keys(data.histCache)) {
    const d = k.split(':').pop();
    if (d < keepFrom) delete data.histCache[k];
  }
  const todo = tickers.filter(t => !(data.histCache[t + ':' + day] && data.histCache[t + ':' + day].price));
  const LIMIT = 8;                     // keep the serverless invocation well inside its timeout
  for (let i = 0; i < todo.length; i += LIMIT) {
    await Promise.all(todo.slice(i, i + LIMIT).map(t => fetchHistoricalClose(t, cutoffMs, data)));
  }
  return data.histCache;
}

function calcPortfolioValue(portfolio, prices) {
  let holdingsValue = 0;
  for (const [ticker, shares] of Object.entries(portfolio.holdings || {})) {
    const price = prices[ticker] || 0;
    holdingsValue += shares * price;
  }
  return (portfolio.cash || 0) + holdingsValue;
}

function calcReturn(currentValue) {
  return ((currentValue - INITIAL_CASH) / INITIAL_CASH) * 100;
}

function getCoverageUniverseList() {
  return Array.from(COVERAGE_UNIVERSE);
}

function hashPassword(password) {
  return crypto.createHash('sha256').update(password).digest('hex');
}

// === Watchlist helpers (multi-watchlist v2) ===
// Storage shape: data.watchlists[uid] = [{id, name, tickers:[{ticker, addedAt}], createdAt}]
const WATCHLIST_LIMIT = 5;
// Matches the frontend's client-side cap (watchlist.js rejects names > 60).
const WATCHLIST_NAME_MAX = 60;
const WATCHLIST_TICKER_RE = /^[A-Z0-9.-]{1,10}$/;

// True when item looks like a migrated watchlist object {id, name, tickers, createdAt}
function isWatchlistListObject(item) {
  return !!item && typeof item === 'object' && !Array.isArray(item) &&
    typeof item.id === 'string' && item.id.length > 0 &&
    Array.isArray(item.tickers);
}

// Short unique-per-user id: wl-<base36 timestamp><random suffix>
function generateWatchlistId(existingIds) {
  const existing = existingIds || new Set();
  let id;
  do {
    id = 'wl-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  } while (existing.has(id));
  return id;
}

// Normalize a single watchlist object to {id, name, tickers:[{ticker, addedAt}], createdAt}.
// Sanitizes name, dedupes/uppercases tickers, fills missing id/createdAt.
function normalizeWatchlistList(list, existingIds) {
  const now = new Date().toISOString();
  const id = (list && typeof list.id === 'string' && list.id) || generateWatchlistId(existingIds);
  const rawName = (list && list.name !== undefined) ? String(list.name).trim() : '';
  const name = (rawName && rawName.length <= WATCHLIST_NAME_MAX) ? rawName : 'My Watchlist';
  const seen = new Set();
  const tickers = [];
  for (const item of (list && Array.isArray(list.tickers) ? list.tickers : [])) {
    const norm = normalizeWatchlistItem(item);
    if (norm && !seen.has(norm.ticker)) {
      seen.add(norm.ticker);
      tickers.push({ ticker: norm.ticker, addedAt: norm.addedAt || now });
    }
  }
  return {
    id,
    name,
    tickers,
    createdAt: (list && typeof list.createdAt === 'string' && list.createdAt) || now
  };
}

// Migrate data.watchlists[uid] to the multi-watchlist shape. Legacy values were
// plain arrays of ticker strings or {ticker, addedAt} objects → wrapped into a
// single {id:'default', name:'My Watchlist', tickers:[...]} list preserving the
// user's tickers. Idempotent — safe to call on every read.
function migrateWatchlists(data) {
  if (!data.watchlists) data.watchlists = {};
  for (const uid of Object.keys(data.watchlists)) {
    const raw = data.watchlists[uid];
    if (!Array.isArray(raw)) {
      data.watchlists[uid] = [];
      continue;
    }
    const hasMigratedList = raw.some(isWatchlistListObject);
    if (!hasMigratedList) {
      // Legacy ticker array (plain strings or {ticker, addedAt} objects)
      if (raw.length === 0) {
        data.watchlists[uid] = [];
        continue;
      }
      const now = new Date().toISOString();
      const seen = new Set();
      const tickers = [];
      for (const item of raw) {
        const norm = normalizeWatchlistItem(item);
        if (norm && !seen.has(norm.ticker)) {
          seen.add(norm.ticker);
          tickers.push({ ticker: norm.ticker, addedAt: norm.addedAt || now });
        }
      }
      data.watchlists[uid] = [{
        id: 'default',
        name: 'My Watchlist',
        tickers,
        createdAt: now
      }];
      continue;
    }
    // Already (partially) migrated — normalize each list, and fold any stray
    // legacy ticker entries (mixed-shape data from a mid-migration write) into
    // the first list so tickers are never silently dropped.
    const existingIds = new Set();
    const lists = [];
    const orphanTickers = [];
    for (const item of raw) {
      if (isWatchlistListObject(item)) {
        const norm = normalizeWatchlistList(item, existingIds);
        existingIds.add(norm.id);
        lists.push(norm);
      } else {
        const norm = normalizeWatchlistItem(item);
        if (norm) orphanTickers.push(norm);
      }
    }
    if (orphanTickers.length) {
      const now = new Date().toISOString();
      let target = lists[0];
      if (!target) {
        target = { id: 'default', name: 'My Watchlist', tickers: [], createdAt: now };
        lists.push(target);
      }
      const seen = new Set(watchlistTickers(target.tickers));
      for (const t of orphanTickers) {
        if (!seen.has(t.ticker)) {
          seen.add(t.ticker);
          target.tickers.push({ ticker: t.ticker, addedAt: t.addedAt || now });
        }
      }
    }
    data.watchlists[uid] = lists;
  }
  return data.watchlists;
}

// Normalize a stored watchlist entry — legacy entries are plain strings,
// newer entries are {ticker, addedAt} objects. Returns {ticker, addedAt} or null.
function normalizeWatchlistItem(item) {
  if (!item) return null;
  const rawTicker = typeof item === 'string' ? item : item.ticker;
  if (typeof rawTicker !== 'string') return null;
  const ticker = rawTicker.trim().toUpperCase();
  if (!ticker) return null;
  const addedAt = (item && typeof item === 'object' && item.addedAt) || null;
  return { ticker, addedAt };
}

// Deduped uppercase ticker strings from a stored watchlist array
function watchlistTickers(watchlist) {
  const seen = new Set();
  for (const item of (watchlist || [])) {
    const norm = normalizeWatchlistItem(item);
    if (norm && !seen.has(norm.ticker)) seen.add(norm.ticker);
  }
  return Array.from(seen);
}

// === Premium helpers ===
function isAccountPremium(data, account) {
  if (!account) return false;
  return account.premium === true || account.premium === 'premium' || account.premium === 'pro';
}

// Canonical plan label so action=me, action=premium and the mutation gate
// always agree (set-premium may store boolean true or 'premium'/'pro' strings).
function premiumPlanLabel(account) {
  if (!account || !account.premium) return 'free';
  if (account.premium === true) return 'premium';
  return account.premium;
}

// === Stateless token system ===
// Tokens are HMAC-signed payloads: no server-side session storage needed
// Format: tok_<base64url(username)>=<base64url(expiresAt_epoch)>=<hex_signature>
const TOKEN_DURATION_MS = 7 * 24 * 60 * 60 * 1000; // 7 days

function toBase64Url(str) {
  return Buffer.from(str).toString('base64url');
}

function fromBase64Url(str) {
  return Buffer.from(str, 'base64url').toString();
}

function generateToken(username) {
  const expiresAt = Date.now() + TOKEN_DURATION_MS;
  const payload = toBase64Url(username) + '.' + toBase64Url(String(expiresAt));
  const sig = crypto.createHmac('sha256', SERVER_SECRET).update(payload).digest('hex').slice(0, 24);
  return 'tok_' + payload + '.' + sig;
}

function verifyToken(token) {
  if (!token || typeof token !== 'string') return null;
  if (!token.startsWith('tok_')) return null;
  const rest = token.slice(4);
  const parts = rest.split('.');
  if (parts.length !== 3) return null;
  const [b64User, b64Expires, sig] = parts;
  const payload = b64User + '.' + b64Expires;
  const expectedSig = crypto.createHmac('sha256', SERVER_SECRET).update(payload).digest('hex').slice(0, 24);
  if (sig !== expectedSig) {
    return null; // Token tampered
  }
  const username = fromBase64Url(b64User);
  const expiresAt = parseInt(fromBase64Url(b64Expires), 10);
  if (Date.now() > expiresAt) {
    return null; // Token expired
  }
  return username;
}

function getAccountFromToken(data, token) {
  const username = verifyToken(token);
  if (!username) return null;
  const account = data.accounts[username];
  return account || null;
}

function resolveUidFromToken(data, token) {
  const account = getAccountFromToken(data, token);
  return account ? account.uid : null;
}

// Parse JSON body (handles edge cases where Vercel doesn't auto-parse)
async function parseBody(req) {
  if (req.body && typeof req.body === 'object' && Object.keys(req.body).length > 0) return req.body;
  try {
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const raw = Buffer.concat(chunks).toString();
    return raw ? JSON.parse(raw) : {};
  } catch { return {}; }
}

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') return res.status(200).end();

  try {
    // Parse body for POST requests (handles Vercel edge cases)
    if (req.method === 'POST') req.body = await parseBody(req);
    const data = await readData();

    // Helper: resolve token → uid (from query or body)
    function resolveUid(req) {
      const token = req.query.token || (req.body && req.body.token) || req.query.uid;
      if (token && token.startsWith('tok_')) {
        const uid = resolveUidFromToken(data, token);
        if (uid) return uid;
      }
      return req.query.uid || (req.body && req.body.uid) || null;
    }

    // === Auth endpoints ===

    // POST /api/hive?action=register
    if (req.method === 'POST' && req.query.action === 'register') {
      const { username, password, displayName } = req.body || {};
      if (!username || !password) {
        return res.status(400).json({ error: 'Username and password are required' });
      }
      const usernameLower = username.toLowerCase().trim();
      if (usernameLower.length < 3) {
        return res.status(400).json({ error: 'Username must be at least 3 characters' });
      }
      if (password.length < 6) {
        return res.status(400).json({ error: 'Password must be at least 6 characters' });
      }
      if (data.accounts[usernameLower]) {
        return res.status(409).json({ error: 'Username already taken' });
      }
      const uid = 'usr_' + crypto.createHash('sha256').update(usernameLower).digest('hex').slice(0, 16);
      const account = {
        username: usernameLower,
        displayName: displayName || username,
        passwordHash: hashPassword(password),
        createdAt: GAME_START,
        uid
      };
      data.accounts[usernameLower] = account;
      // Ensure portfolio exists
      if (!data.portfolios[uid]) {
        data.portfolios[uid] = {
          uid,
          displayName: account.displayName,
          photoURL: null,
          cash: INITIAL_CASH,
          holdings: {},
          trades: [],
          createdAt: new Date().toISOString()
        };
      }
      await writeData(data);
      const token = generateToken(usernameLower);
      return res.json({
        status: 'ok',
        token,
        user: { uid, displayName: account.displayName, username: usernameLower }
      });
    }

    // POST /api/hive?action=login
    if (req.method === 'POST' && req.query.action === 'login') {
      const { username, password } = req.body || {};
      if (!username || !password) {
        return res.status(400).json({ error: 'Username and password are required' });
      }
      const usernameLower = username.toLowerCase().trim();
      const account = data.accounts[usernameLower];
      if (!account || account.passwordHash !== hashPassword(password)) {
        return res.status(401).json({ error: 'Invalid username or password' });
      }
      const token = generateToken(usernameLower);
      return res.json({
        status: 'ok',
        token,
        user: { uid: account.uid, displayName: account.displayName, username: usernameLower }
      });
    }

    // GET /api/hive?action=me&token=X
    if (req.method === 'GET' && req.query.action === 'me') {
      const token = req.query.token;
      const account = getAccountFromToken(data, token);
      if (!account) {
        return res.json({ authenticated: false });
      }
      return res.json({
        authenticated: true,
        uid: account.uid,
        displayName: account.displayName,
        username: account.username,
        createdAt: account.createdAt,
        photoURL: account.photoURL || null,
        isPremium: isAccountPremium(data, account),
        premiumPlan: premiumPlanLabel(account),
        premiumSince: account.premiumSince || null,
        email: account.email || null
      });
    }

    // POST /api/hive?action=google-auth
    if (req.method === 'POST' && req.query.action === 'google-auth') {
      const { credential } = req.body || {};
      if (!credential) {
        return res.status(400).json({ error: 'Google credential required' });
      }
      let googleUser;
      try {
        const verifyUrl = `https://oauth2.googleapis.com/tokeninfo?id_token=${credential}`;
        const verifyResp = await fetch(verifyUrl, { signal: AbortSignal.timeout(5000) });
        if (!verifyResp.ok) {
          return res.status(401).json({ error: 'Invalid Google credential' });
        }
        googleUser = await verifyResp.json();
      } catch (err) {
        return res.status(502).json({ error: 'Failed to verify Google credential' });
      }

      const googleId = googleUser.sub;
      const email = googleUser.email || '';
      const googleName = googleUser.name || email.split('@')[0] || 'Google User';
      const photo = googleUser.picture || null;
      const googleUsername = 'google_' + googleId;

      let account = data.accounts[googleUsername];
      if (!account) {
        const uid = 'usr_' + crypto.createHash('sha256').update(googleUsername).digest('hex').slice(0, 16);
        account = {
          username: googleUsername,
          displayName: googleName,
          passwordHash: '',
          createdAt: GAME_START,
          uid,
          googleId,
          email,
          photoURL: photo
        };
        data.accounts[googleUsername] = account;
        data.portfolios[uid] = {
          uid,
          displayName: googleName,
          photoURL: photo,
          cash: INITIAL_CASH,
          holdings: {},
          trades: [],
          createdAt: new Date().toISOString()
        };
      } else {
        account.displayName = googleName;
        if (photo) account.photoURL = photo;
        if (data.portfolios[account.uid]) {
          data.portfolios[account.uid].displayName = googleName;
          data.portfolios[account.uid].photoURL = photo;
        }
      }

      await writeData(data);
      const token = generateToken(googleUsername);
      return res.json({
        status: 'ok',
        token,
        user: { uid: account.uid, displayName: account.displayName, username: googleUsername, photoURL: photo }
      });
    }

    // === GET /api/hive?meta ===
    if (req.method === 'GET' && req.query.meta === 'true') {
      const portfolios = Object.values(data.portfolios);
      const allTickers = new Set();
      for (const p of portfolios) {
        if (p.holdings) Object.keys(p.holdings).forEach(t => allTickers.add(t));
      }
      const prices = await getPricesForTickers(Array.from(allTickers), data);
      await writeData(data);

      let totalValue = 0;
      let topGainer = null;
      let topLoser = null;
      let bestReturn = -Infinity;
      let worstReturn = Infinity;

      for (const p of portfolios) {
        const val = calcPortfolioValue(p, prices);
        const ret = calcReturn(val);
        totalValue += val;
        if (ret > bestReturn) { bestReturn = ret; topGainer = p; }
        if (ret < worstReturn) { worstReturn = ret; topLoser = p; }
      }

      const stocksList = getCoverageUniverseList().map(t => ({
        ticker: t,
        name: (COMPANY_INFO[t] || {}).name || t,
        sector: (COMPANY_INFO[t] || {}).sector || 'Other'
      }));

      return res.json({
        totalUsers: portfolios.length,
        totalTrades: portfolios.reduce((s, p) => s + (p.trades || []).length, 0),
        totalPortfolioValue: totalValue,
        averageReturn: portfolios.length ? calcReturn(totalValue / portfolios.length) : 0,
        topGainer: topGainer ? { uid: topGainer.uid, displayName: topGainer.displayName, return: bestReturn } : null,
        topLoser: topLoser ? { uid: topLoser.uid, displayName: topLoser.displayName, return: worstReturn } : null,
        coverageUniverse: stocksList
      });
    }

    // === GET /api/hive?stocks=true ===
    if (req.method === 'GET' && req.query.stocks === 'true') {
      const allTickers = Array.from(COVERAGE_UNIVERSE);
      const stocksList = allTickers.map(t => ({
        ticker: t,
        name: (COMPANY_INFO[t] || {}).name || t,
        sector: (COMPANY_INFO[t] || {}).sector || 'Other'
      }));

      return res.json({
        stocks: stocksList
      });
    }

    // === GET /api/hive?leaderboard=XXX ===
    if (req.method === 'GET' && req.query.leaderboard) {
      const period = req.query.leaderboard;
      const portfolios = Object.values(data.portfolios);
      const allTickers = new Set();
      for (const p of portfolios) {
        if (p.holdings) Object.keys(p.holdings).forEach(t => allTickers.add(t));
      }
      const prices = await getPricesForTickers(Array.from(allTickers), data);
      await writeData(data);

      const now = new Date();
      const periodMs = period === 'weekly' ? 7 * 24 * 60 * 60 * 1000 :
                       period === 'monthly' ? 30 * 24 * 60 * 60 * 1000 : null;
      const cutoffMs = periodMs ? now.getTime() - periodMs : 0;

      // Fetch the closes for the cutoff date before the entries are built: without them the
      // period-start portfolio can only be valued at today's prices, which zeroes out every
      // position the trader did not touch during the window.
      if (periodMs) {
        const heldTickers = new Set();
        for (const p of portfolios) {
          for (const [tk, sh] of Object.entries(p.holdings || {})) {
            if (sh > 0) heldTickers.add(tk);
          }
        }
        await prefetchHistoricalCloses(Array.from(heldTickers), cutoffMs, data);
        await writeData(data);
      }

      const entries = portfolios.map(p => {
        const currentValue = calcPortfolioValue(p, prices);

        if (!periodMs) {
          // All-time: compare to initial cash
          const ret = calcReturn(currentValue);
          return {
            uid: p.uid,
            displayName: p.displayName || 'Anonymous',
            photoURL: p.photoURL || null,
            cash: p.cash,
            holdings: p.holdings,
            value: Math.round(currentValue * 100) / 100,
            return: Math.round(ret * 100) / 100,
            trades: (p.trades || []).length,
            createdAt: GAME_START
          };
        }

        // Weekly/Monthly: reconstruct portfolio at period start
        const cutoff = new Date(now.getTime() - periodMs);
        const trades = p.trades || [];
        const periodTrades = trades.filter(t => new Date(t.date) >= cutoff);

        // Start from current state, undo period trades to get period-start state
        let startCash = p.cash || 0;
        const startHoldings = { ...(p.holdings || {}) };

        for (const t of [...periodTrades].reverse()) {
          if (t.action === 'buy') {
            startCash += t.shares * t.price;
            startHoldings[t.ticker] = (startHoldings[t.ticker] || 0) - t.shares;
            if (startHoldings[t.ticker] <= 0) delete startHoldings[t.ticker];
          } else if (t.action === 'sell') {
            startCash -= t.shares * t.price;
            startHoldings[t.ticker] = (startHoldings[t.ticker] || 0) + t.shares;
          }
        }

        // Calculate start value at the cutoff close, falling back to today's price when the
        // historical lookup failed (offline ticker, rate limit) so a period never reads 0.00%
        // just because a fetch failed.
        let startHoldingsValue = 0;
        for (const [ticker, shares] of Object.entries(startHoldings)) {
          if (shares > 0) {
            const hist = readHistoricalClose(ticker, cutoffMs, data);
            startHoldingsValue += shares * (hist || prices[ticker] || 0);
          }
        }
        const startValue = startCash + startHoldingsValue;

        // Period return
        const periodReturn = startValue > 0
          ? ((currentValue - startValue) / startValue) * 100
          : 0;

        return {
          uid: p.uid,
          displayName: p.displayName || 'Anonymous',
          photoURL: p.photoURL || null,
          cash: p.cash,
          holdings: p.holdings,
          value: Math.round(currentValue * 100) / 100,
          return: Math.round(periodReturn * 100) / 100,
          trades: periodTrades.length,
          createdAt: GAME_START
        };
      });

      entries.sort((a, b) => b.return - a.return);
      const top50 = entries.slice(0, 50).map((e, i) => ({ rank: i + 1, ...e }));

      return res.json({ period, leaderboard: top50, totalParticipants: portfolios.length });
    }

    // === GET /api/hive?signal-master ===
    if (req.method === 'GET' && req.query['signal-master'] === 'true') {
      const portfolios = Object.values(data.portfolios);
      if (portfolios.length === 0) {
        return res.json({ holdings: {}, topHoldings: [], totalPortfolios: 0 });
      }

      const allTickers = new Set();
      for (const p of portfolios) {
        if (p.holdings) Object.keys(p.holdings).forEach(t => allTickers.add(t));
      }
      const prices = await getPricesForTickers(Array.from(allTickers), data);
      await writeData(data);

      const ranked = portfolios.map(p => ({
        ...p,
        value: calcPortfolioValue(p, prices),
        ret: calcReturn(calcPortfolioValue(p, prices))
      }));
      ranked.sort((a, b) => b.ret - a.ret);

      const topCount = Math.max(1, Math.ceil(ranked.length * 0.1));
      const topPortfolios = ranked.slice(0, topCount);

      const aggregated = {};
      let totalAggValue = 0;
      for (const p of topPortfolios) {
        for (const [ticker, shares] of Object.entries(p.holdings || {})) {
          const price = prices[ticker] || 0;
          const val = shares * price;
          aggregated[ticker] = (aggregated[ticker] || 0) + val;
          totalAggValue += val;
        }
      }

      const topHoldings = Object.entries(aggregated)
        .map(([ticker, value]) => ({
          ticker,
          value: Math.round(value * 100) / 100,
          allocation: totalAggValue > 0 ? Math.round((value / totalAggValue) * 10000) / 100 : 0,
          price: prices[ticker] || 0
        }))
        .sort((a, b) => b.allocation - a.allocation);

      return res.json({
        holdings: topHoldings,
        totalPortfolios: topPortfolios.length,
        totalAggValue: Math.round(totalAggValue * 100) / 100,
        topCount
      });
    }

    // === GET /api/hive?uid=XXX (or ?token=XXX) ===
    // Portfolio lookup — only for requests WITHOUT an action parameter
    if (req.method === 'GET' && (req.query.uid || req.query.token) && !req.query.action) {
      const uid = resolveUid(req);
      if (!uid) {
        return res.status(400).json({ error: 'User ID or valid token required' });
      }
      let portfolio = data.portfolios[uid];

      if (!portfolio) {
        portfolio = {
          uid,
          displayName: req.query.displayName || 'Anonymous',
          photoURL: req.query.photoURL || null,
          cash: INITIAL_CASH,
          holdings: {},
          trades: [],
          createdAt: new Date().toISOString()
        };
        data.portfolios[uid] = portfolio;
        await writeData(data);
      }

      if (req.query.displayName) portfolio.displayName = req.query.displayName;
      if (req.query.photoURL) portfolio.photoURL = req.query.photoURL;
      // Keep the account record in sync so action=me (auth.js's source of
      // truth for hive_user) reflects profile updates instead of going stale.
      if (req.query.token) {
        const account = getAccountFromToken(data, req.query.token);
        if (account && account.uid === uid) {
          if (req.query.displayName) account.displayName = req.query.displayName;
          if (req.query.photoURL) account.photoURL = req.query.photoURL;
        }
      }
      await writeData(data);

      const tickers = Object.keys(portfolio.holdings || {});
      const prices = await getPricesForTickers(tickers, data);
      await writeData(data);

      const holdingsWithPrices = {};
      let totalHoldingsValue = 0;
      for (const [ticker, shares] of Object.entries(portfolio.holdings || {})) {
        const price = prices[ticker] || 0;
        const value = shares * price;
        holdingsWithPrices[ticker] = { shares, price, value: Math.round(value * 100) / 100 };
        totalHoldingsValue += value;
      }

      const totalValue = portfolio.cash + totalHoldingsValue;
      const pctReturn = calcReturn(totalValue);

      return res.json({
        uid: portfolio.uid,
        displayName: portfolio.displayName,
        photoURL: portfolio.photoURL,
        cash: portfolio.cash,
        holdings: holdingsWithPrices,
        totalHoldingsValue: Math.round(totalHoldingsValue * 100) / 100,
        totalValue: Math.round(totalValue * 100) / 100,
        return: Math.round(pctReturn * 100) / 100,
        trades: portfolio.trades.slice(-50).reverse(),
        createdAt: portfolio.createdAt
      });
    }

    // === POST /api/hive (submit trade) ===
    // Trade submission only applies to requests WITHOUT an action parameter
    // (mirrors the portfolio-lookup guard above; action routes like
    // watchlist/set-premium are handled below)
    if (req.method === 'POST' && !req.query.action) {
      const uid = resolveUid(req);
      const { ticker, action, shares } = req.body || {};

      if (!uid) {
        return res.status(400).json({ error: 'Authentication required — provide uid or token' });
      }
      if (!ticker || !action || !shares) {
        return res.status(400).json({ error: 'Missing required fields: ticker, action, shares' });
      }

      const tickerUpper = ticker.toUpperCase();
      if (!COVERAGE_UNIVERSE.has(tickerUpper)) {
        return res.status(400).json({ error: `Ticker ${tickerUpper} is not in our coverage universe` });
      }

      if (!['buy', 'sell'].includes(action)) {
        return res.status(400).json({ error: 'Action must be "buy" or "sell"' });
      }

      const numShares = parseInt(shares, 10);
      if (isNaN(numShares) || numShares <= 0) {
        return res.status(400).json({ error: 'Shares must be a positive integer' });
      }

      let portfolio = data.portfolios[uid];
      if (!portfolio) {
        portfolio = {
          uid,
          displayName: req.body.displayName || 'Anonymous',
          photoURL: req.body.photoURL || null,
          cash: INITIAL_CASH,
          holdings: {},
          trades: [],
          createdAt: new Date().toISOString()
        };
        data.portfolios[uid] = portfolio;
      }

      if (req.body.displayName) portfolio.displayName = req.body.displayName;
      if (req.body.photoURL) portfolio.photoURL = req.body.photoURL;

      const price = await getCurrentPrice(tickerUpper, data);
      if (!price) {
        return res.status(503).json({ error: `Unable to fetch price for ${tickerUpper}` });
      }

      const currentHoldings = { ...portfolio.holdings };
      const currentCash = portfolio.cash;
      const currentHoldingShares = currentHoldings[tickerUpper] || 0;

      if (action === 'buy') {
        const cost = price * numShares;
        if (cost > currentCash) {
          return res.status(400).json({ error: `Insufficient cash. Need $${cost.toFixed(2)}, have $${currentCash.toFixed(2)}` });
        }

        const newHoldings = { ...currentHoldings, [tickerUpper]: currentHoldingShares + numShares };
        const tempPrices = await getPricesForTickers(Object.keys(newHoldings), data);
        tempPrices[tickerUpper] = price;
        const totalVal = calcPortfolioValue({ cash: currentCash - cost, holdings: newHoldings }, tempPrices);
        const tickerVal = (currentHoldingShares + numShares) * price;
        const alloc = tickerVal / totalVal;

        if (alloc > MAX_ALLOCATION) {
          return res.status(400).json({ error: `Maximum 40% allocation per ticker. Current would be ${(alloc * 100).toFixed(1)}%` });
        }

        const uniqueTickers = Object.keys(newHoldings).filter(t => newHoldings[t] > 0).length;
        if (uniqueTickers > MAX_STOCKS) {
          return res.status(400).json({ error: `Maximum ${MAX_STOCKS} unique stocks per portfolio` });
        }

        portfolio.cash = currentCash - cost;
        portfolio.holdings = newHoldings;
      } else {
        if (currentHoldingShares < numShares) {
          return res.status(400).json({ error: `Not enough shares. You have ${currentHoldingShares} shares of ${tickerUpper}` });
        }

        const newHoldings = { ...currentHoldings };
        newHoldings[tickerUpper] = currentHoldingShares - numShares;
        if (newHoldings[tickerUpper] <= 0) delete newHoldings[tickerUpper];

        const uniqueTickers = Object.keys(newHoldings).filter(t => newHoldings[t] > 0).length;
        if (uniqueTickers > 0 && uniqueTickers < MIN_STOCKS) {
          return res.status(400).json({ error: `Minimum ${MIN_STOCKS} unique stocks required` });
        }

        const proceeds = price * numShares;
        portfolio.cash = currentCash + proceeds;
        portfolio.holdings = newHoldings;
      }

      portfolio.trades.push({
        ticker: tickerUpper,
        action,
        shares: numShares,
        price: Math.round(price * 100) / 100,
        date: new Date().toISOString()
      });

      await writeData(data);

      return res.json({
        status: 'success',
        trade: { ticker: tickerUpper, action, shares: numShares, price: Math.round(price * 100) / 100 },
        cash: Math.round(portfolio.cash * 100) / 100,
        holdings: portfolio.holdings
      });
    }

    // === Watchlist CRUD (multi-watchlist v2) ===
    // GET  /api/hive?action=watchlist&op=list&token=X
    // POST /api/hive?action=watchlist&op=create  {name, token}
    // POST /api/hive?action=watchlist&op=rename  {id, name, token}
    // POST /api/hive?action=watchlist&op=delete  {id, token}
    // POST /api/hive?action=watchlist&op=add     {id, ticker, token}
    // POST /api/hive?action=watchlist&op=remove  {id, ticker, token}
    // list = any logged-in user; all mutations = premium members only.
    // Every response carries the FULL watchlists array (new shape). The legacy
    // `watchlist` key (first list's items) is kept for old callers.
    if (req.query.action === 'watchlist') {
      const token = req.query.token || (req.body && req.body.token);
      const account = getAccountFromToken(data, token);
      if (!account) {
        return res.status(401).json({ error: 'Authentication required' });
      }
      const uid = account.uid;
      const op = req.query.op || 'list';
      const body = req.body || {};
      // Read params from body first, fall back to query (tolerant of GET-style calls)
      const param = key => (body[key] !== undefined ? body[key] : req.query[key]);

      // --- list: any logged-in user (read-only for watchlists) ---
      // Price fetching is slow, so it runs OUTSIDE the mutation lock; only the
      // price-cache write goes through the lock (with a fresh read) so it can
      // never clobber a concurrent mutation's commit.
      if (op === 'list') {
        // Ensure this user's entry exists and is in the v2 shape (idempotent)
        migrateWatchlists(data);
        let lists = data.watchlists[uid];
        if (!Array.isArray(lists)) {
          lists = [];
          data.watchlists[uid] = lists;
        }
        // Enrich the first list's tickers for the legacy renderer
        const firstTickers = lists[0] ? watchlistTickers(lists[0].tickers) : [];
        const prices = await getPricesForTickers(firstTickers, data);
        const items = firstTickers.map(ticker => ({
          ticker,
          name: (COMPANY_INFO[ticker] || {}).name || ticker,
          sector: (COMPANY_INFO[ticker] || {}).sector || 'Other',
          price: prices[ticker] || null
        }));
        await serializeMutation(async () => {
          const fresh = await readData();
          for (const [t, price] of Object.entries(prices)) {
            if (price && !(fresh.priceCache[t] && fresh.priceCache[t].price)) {
              fresh.priceCache[t] = { price, updatedAt: new Date().toISOString() };
            }
          }
          await writeData(fresh);
        });
        return res.json({ status: 'ok', watchlists: lists, watchlist: items });
      }

      // --- mutations: premium gate + serialized read-modify-write ---
      // The whole read→mutate→write sequence is chained on a promise queue and
      // re-reads data inside the lock, so rapid concurrent mutations on the same
      // store can't lose updates or double-insert a ticker.
      return serializeMutation(async () => {
        const fresh = await readData();
        const freshAccount = getAccountFromToken(fresh, token);
        if (!freshAccount) {
          return res.status(401).json({ error: 'Authentication required' });
        }
        if (!isAccountPremium(fresh, freshAccount)) {
          return res.status(403).json({ error: 'Premium membership required to manage watchlists' });
        }

        // Ensure this user's entry exists and is in the v2 shape (idempotent)
        migrateWatchlists(fresh);
        let lists = fresh.watchlists[freshAccount.uid];
        if (!Array.isArray(lists)) {
          lists = [];
          fresh.watchlists[freshAccount.uid] = lists;
        }

        if (op === 'create') {
          const name = (param('name') !== undefined ? String(param('name')) : '').trim();
          if (!name || name.length > WATCHLIST_NAME_MAX) {
            return res.status(400).json({ error: `Watchlist name must be 1-${WATCHLIST_NAME_MAX} characters` });
          }
          if (lists.length >= WATCHLIST_LIMIT) {
            return res.status(400).json({ error: `Watchlist limit reached (max ${WATCHLIST_LIMIT})` });
          }
          if (lists.some(l => l.name.toLowerCase() === name.toLowerCase())) {
            return res.status(400).json({ error: 'A watchlist with that name already exists' });
          }
          lists.push({
            id: generateWatchlistId(new Set(lists.map(l => l.id))),
            name,
            tickers: [],
            createdAt: new Date().toISOString()
          });
          await writeData(fresh);
          return res.json({ status: 'ok', watchlists: lists, watchlist: lists[0] ? lists[0].tickers : [] });
        }

        if (op === 'rename') {
          const target = lists.find(l => l.id === param('id'));
          if (!target) {
            return res.status(400).json({ error: 'Watchlist not found' });
          }
          const name = (param('name') !== undefined ? String(param('name')) : '').trim();
          if (!name || name.length > WATCHLIST_NAME_MAX) {
            return res.status(400).json({ error: `Watchlist name must be 1-${WATCHLIST_NAME_MAX} characters` });
          }
          if (lists.some(l => l.id !== target.id && l.name.toLowerCase() === name.toLowerCase())) {
            return res.status(400).json({ error: 'A watchlist with that name already exists' });
          }
          target.name = name;
          await writeData(fresh);
          return res.json({ status: 'ok', watchlists: lists, watchlist: lists[0] ? lists[0].tickers : [] });
        }

        if (op === 'delete') {
          const idx = lists.findIndex(l => l.id === param('id'));
          if (idx === -1) {
            return res.status(400).json({ error: 'Watchlist not found' });
          }
          lists.splice(idx, 1);
          await writeData(fresh);
          return res.json({ status: 'ok', watchlists: lists, watchlist: lists[0] ? lists[0].tickers : [] });
        }

        if (op === 'add' || op === 'remove') {
          const id = param('id');
          let target = lists.find(l => l.id === id);
          if (!target && (id === undefined || id === null || id === '')) {
            // Legacy caller (no id): operate on the first list — or auto-create
            // the default 'My Watchlist' list on add, mirroring the old behavior
            target = lists[0];
            if (!target && op === 'add') {
              target = { id: 'default', name: 'My Watchlist', tickers: [], createdAt: new Date().toISOString() };
              lists.push(target);
            }
          }
          if (!target) {
            return res.status(400).json({ error: 'Watchlist not found' });
          }
          const rawTicker = param('ticker') !== undefined ? String(param('ticker')) : '';
          const tickerUpper = rawTicker.trim().toUpperCase();
          if (!tickerUpper || !WATCHLIST_TICKER_RE.test(tickerUpper)) {
            return res.status(400).json({ error: 'Ticker must be 1-10 characters (A-Z, 0-9, . or -)' });
          }
          if (op === 'add') {
            // Dedupe case-insensitively; keep existing entry's addedAt
            if (!watchlistTickers(target.tickers).includes(tickerUpper)) {
              target.tickers.push({ ticker: tickerUpper, addedAt: new Date().toISOString() });
            }
          } else {
            target.tickers = target.tickers.filter(item => {
              const norm = normalizeWatchlistItem(item);
              return !norm || norm.ticker !== tickerUpper;
            });
          }
          await writeData(fresh);
          return res.json({ status: 'ok', watchlists: lists, watchlist: lists[0] ? lists[0].tickers : [] });
        }

        return res.status(400).json({ error: 'Invalid watchlist operation' });
      });
    }

    // === Check premium status ===
    // GET /api/hive?action=premium&token=X
    if (req.method === 'GET' && req.query.action === 'premium') {
      const token = req.query.token;
      const account = getAccountFromToken(data, token);
      if (!account) {
        return res.json({ premium: false });
      }
      return res.json({
        premium: isAccountPremium(data, account),
        plan: premiumPlanLabel(account),
        since: account.premiumSince || null
      });
    }

    // === Pulse AI quota tracking ===
    // GET /api/hive?action=pulse-count&token=X — returns today's count
    // POST /api/hive?action=pulse-count&token=X&increment=1 — increments count (also via GET with &increment=1)
    if (req.query.action === 'pulse-count') {
      const token = req.query.token;
      const account = getAccountFromToken(data, token);
      if (!account) {
        return res.status(401).json({ error: 'Authentication required' });
      }
      const today = new Date().toISOString().slice(0, 10);
      if (!data.pulseQuotas) data.pulseQuotas = {};
      if (!data.pulseQuotas[today]) data.pulseQuotas[today] = {};
      const count = data.pulseQuotas[today][account.username] || 0;

      // If this is an increment request (POST or GET with increment=1)
      if (req.method === 'POST' || req.query.increment === '1') {
        data.pulseQuotas[today][account.username] = count + 1;
        await writeData(data);
        return res.json({ count: count + 1, date: today, remaining: 4 - count });
      }

      return res.json({ count, date: today, remaining: 5 - count });
    }

    // === Admin: Grant premium via webhook (POST, admin_key in env) ===
    // POST /api/hive?action=set-premium
    // Body: { admin_key, email, plan, customerId, subscriptionId, hiveUid }
    if (req.method === 'POST' && req.query.action === 'set-premium') {
      const { admin_key, email, plan, hiveUid } = req.body || {};
      if (!admin_key || admin_key !== ADMIN_KEY) {
        return res.status(403).json({ error: 'Forbidden: invalid admin_key' });
      }
      // Look up account by uid (session.metadata.hive_uid)
      let account = null;
      let username = null;
      if (hiveUid) {
        for (const [uname, acct] of Object.entries(data.accounts)) {
          if (acct.uid === hiveUid) {
            account = acct;
            username = uname;
            break;
          }
        }
      }
      // Fallback: look up by email
      if (!account && email) {
        const emailLower = email.toLowerCase().trim();
        for (const [uname, acct] of Object.entries(data.accounts)) {
          if (acct.email && acct.email.toLowerCase() === emailLower) {
            account = acct;
            username = uname;
            break;
          }
        }
      }
      if (!account) {
        return res.status(404).json({ error: 'User not found by uid or email' });
      }
      account.premium = plan || 'premium';
      account.premiumSince = new Date().toISOString();
      // Store Stripe metadata for cancellation lookups
      const { customerId, subscriptionId } = req.body || {};
      if (customerId) account.customerId = customerId;
      if (subscriptionId) account.subscriptionId = subscriptionId;
      await writeData(data);
      return res.json({ status: 'ok', username, plan: account.premium });
    }

    // === Admin: Cancel premium via webhook (POST, admin_key in env) ===
    // POST /api/hive?action=cancel-premium
    // Body: { admin_key, customerId }
    if (req.method === 'POST' && req.query.action === 'cancel-premium') {
      const { admin_key, customerId } = req.body || {};
      if (!admin_key || admin_key !== ADMIN_KEY) {
        return res.status(403).json({ error: 'Forbidden: invalid admin_key' });
      }
      // Find account with matching customerId (stored as premium metadata)
      let account = null;
      let username = null;
      for (const [uname, acct] of Object.entries(data.accounts)) {
        if (acct.customerId === customerId) {
          account = acct;
          username = uname;
          break;
        }
      }
      // If no match by customerId, iterate all premium accounts and clear them
      // (webhook may not have customerId on first setup)
      if (!account && customerId) {
        // Mark all accounts whose premium was set via this customer
        for (const [uname, acct] of Object.entries(data.accounts)) {
          if (acct.premium) {
            account = acct;
            username = uname;
            break;
          }
        }
      }
      if (!account) {
        return res.status(404).json({ error: 'No premium account found' });
      }
      account.premium = false;
      account.premiumSince = null;
      await writeData(data);
      return res.json({ status: 'ok', username, plan: 'free' });
    }

    // === Admin: Grant premium (GET, admin_key in query for reliability) ===
    // GET /api/hive?action=set-premium&username=X&admin_key=<env>&plan=premium
    if (req.method === 'GET' && req.query.action === 'set-premium') {
      const { username, admin_key, plan, since } = req.query;
      if (!admin_key || admin_key !== ADMIN_KEY) {
        return res.status(403).json({ error: 'Forbidden' });
      }
      const usernameLower = (username || '').toLowerCase().trim();
      const account = data.accounts[usernameLower];
      if (!account) {
        return res.status(404).json({ error: 'User not found' });
      }
      account.premium = plan || 'premium';
      account.premiumSince = since || new Date().toISOString();
      await writeData(data);
      return res.json({ status: 'ok', username: usernameLower, plan: account.premium });
    }

    return res.status(405).json({ error: 'Method not allowed' });

  } catch (err) {
    console.error('Hive error:', err);
    return res.status(500).json({ error: 'Something went wrong', detail: err.message || String(err) });
  }
}
