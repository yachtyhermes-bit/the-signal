// Newsletter signup — Vercel serverless function
//
// POST /api/newsletter   { email, source? }
//   → { ok: true, alreadySubscribed: false, message }   (new subscriber persisted)
//   → { ok: true, alreadySubscribed: true, message }    (email already on the list)
//   → 4xx/5xx { ok: false, error }                      (nothing persisted — the UI says so)
//
// Storage: data/newsletter-subscribers.json in the repo, read/written through the
// GitHub Contents API — the same persistence pattern api/hive.mjs uses for
// data/hive-data.json. GitHub is the source of truth because Vercel's function
// filesystem is ephemeral; a write is only reported as success once GitHub accepted it.
//
// The file is deliberately NOT served by the site: build.js excludes it from the
// dist/data copy, and this handler never echoes the subscriber list back (no GET).

import crypto from 'crypto';
import fs from 'fs';
const GITHUB_TOKEN = process.env.GITHUB_TOKEN || '';
const GITHUB_OWNER = 'yachtyhermes-bit';
const GITHUB_REPO = 'the-signal';
const GITHUB_PATH = 'data/newsletter-subscribers.json';
const GITHUB_BRANCH = 'main';
const RAW_URL = `https://raw.githubusercontent.com/${GITHUB_OWNER}/${GITHUB_REPO}/${GITHUB_BRANCH}/${GITHUB_PATH}`;
const API_URL = `https://api.github.com/repos/${GITHUB_OWNER}/${GITHUB_REPO}/contents/${GITHUB_PATH}`;

// Normalize whatever is in the file into { subscribers: [...] }.
// Tolerates a bare array or an array of email strings from manual edits.
function normalizeStore(raw) {
  let list = [];
  if (Array.isArray(raw)) list = raw;
  else if (raw && Array.isArray(raw.subscribers)) list = raw.subscribers;
  const subscribers = [];
  const seen = new Set();
  for (const item of list) {
    const obj = typeof item === 'string' ? { email: item } : (item || {});
    const email = String(obj.email || '').trim().toLowerCase();
    if (!email || seen.has(email)) continue;
    seen.add(email);
    subscribers.push({
      email,
      subscribedAt: obj.subscribedAt || null,
      source: obj.source || 'unknown',
      tier: obj.tier || 'free',
      status: obj.status || 'active',
      unsubToken: obj.unsubToken || null,
    });
  }
  return {
    subscribers,
    updatedAt: (raw && raw.updatedAt) || null,
    count: subscribers.length,
  };
}

async function readRemote() {
  // Authenticated Contents API first: it is the same snapshot the sha we write against
  // comes from (raw.githubusercontent is CDN-cached for a minute and reading it right
  // after a write can resurrect the previous list and drop the newest subscriber).
  if (GITHUB_TOKEN) {
    try {
      const res = await fetch(`${API_URL}?ref=${GITHUB_BRANCH}&t=${Date.now()}`, {
        headers: {
          'Authorization': `token ${GITHUB_TOKEN}`,
          'Accept': 'application/vnd.github+json',
          'Cache-Control': 'no-cache',
        },
        signal: AbortSignal.timeout(8000),
      });
      if (res.ok) {
        const j = await res.json();
        if (j && j.content) return normalizeStore(JSON.parse(Buffer.from(j.content, 'base64').toString('utf8')));
      } else if (res.status === 404) {
        return { subscribers: [], updatedAt: null, count: 0 };
      }
    } catch { /* fall through to raw */ }
  }
  try {
    const res = await fetch(`${RAW_URL}?t=${Date.now()}`, {
      signal: AbortSignal.timeout(8000),
      headers: { 'Cache-Control': 'no-cache' },
    });
    if (res.ok) return normalizeStore(await res.json());
  } catch { /* fall through to local copy */ }
  // Warm-invocation cache on /tmp
  try {
    const txt = fs.readFileSync('/tmp/newsletter-subscribers.json', 'utf8');
    return normalizeStore(JSON.parse(txt));
  } catch { /* cold start with no file yet */ }
  return { subscribers: [], updatedAt: null, count: 0 };
}

async function writeRemote(store) {
  if (!GITHUB_TOKEN) {
    return { ok: false, error: 'Newsletter storage is not configured (missing GITHUB_TOKEN).' };
  }
  const body_json = {
    subscribers: store.subscribers,
    updatedAt: new Date().toISOString(),
    count: store.subscribers.length,
  };
  const content = Buffer.from(JSON.stringify(body_json, null, 2) + '\n').toString('base64');

  for (let attempt = 0; attempt < 3; attempt++) {
    let sha = null;
    try {
      const getResp = await fetch(API_URL, {
        headers: { 'Authorization': `token ${GITHUB_TOKEN}`, 'Accept': 'application/vnd.github+json' },
        signal: AbortSignal.timeout(8000),
      });
      if (getResp.ok) sha = (await getResp.json()).sha;
      else if (getResp.status !== 404) {
        return { ok: false, error: `Storage read failed (${getResp.status})` };
      }
    } catch (e) {
      return { ok: false, error: 'Storage read timed out' };
    }

    const payload = { message: 'Update newsletter subscribers', content, branch: GITHUB_BRANCH };
    if (sha) payload.sha = sha;

    try {
      const putResp = await fetch(API_URL, {
        method: 'PUT',
        headers: {
          'Authorization': `token ${GITHUB_TOKEN}`,
          'Content-Type': 'application/json',
          'Accept': 'application/vnd.github+json',
        },
        body: JSON.stringify(payload),
        signal: AbortSignal.timeout(10000),
      });
      if (putResp.ok) {
        try {
          fs.writeFileSync('/tmp/newsletter-subscribers.json', JSON.stringify(body_json, null, 2));
        } catch { /* non-fatal */ }
        return { ok: true };
      }
      // 409/422 = SHA moved (someone else wrote between our read and write) —
      // report a conflict so the caller re-reads and re-applies the append.
      if (putResp.status === 409 || putResp.status === 422) {
        return { ok: false, conflict: true };
      }
      if (putResp.status !== 409 && putResp.status !== 422) {
        const t = await putResp.text();
        console.error(`newsletter: GitHub PUT failed (${putResp.status}): ${t.slice(0, 200)}`);
        return { ok: false, error: `Storage write failed (${putResp.status})` };
      }
    } catch (e) {
      return { ok: false, error: 'Storage write timed out' };
    }
  }
  return { ok: false, error: 'Storage write conflicted repeatedly' };
}

// Serialize read-modify-write inside this instance so two overlapping requests
// can't both append the same address or clobber each other's snapshot.
let writeChain = Promise.resolve();
function serialize(fn) {
  const run = writeChain.then(fn, fn);
  writeChain = run.then(() => {}, () => {});
  return run;
}

// Best-effort per-IP throttle (per warm instance): 10 signups/minute.
const hits = new Map();
function throttled(ip) {
  const now = Date.now();
  const arr = (hits.get(ip) || []).filter((t) => now - t < 60000);
  if (arr.length >= 10) { hits.set(ip, arr); return true; }
  arr.push(now);
  hits.set(ip, arr);
  if (hits.size > 2000) hits.clear();
  return false;
}

async function parseBody(req) {
  if (req.body && typeof req.body === 'object' && Object.keys(req.body).length > 0) return req.body;
  try {
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const raw = Buffer.concat(chunks).toString();
    return raw ? JSON.parse(raw) : {};
  } catch { return {}; }
}

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  res.setHeader('Cache-Control', 'no-store');

  if (req.method === 'OPTIONS') return res.status(200).end();
  if (req.method !== 'POST') return res.status(405).json({ ok: false, error: 'Method not allowed' });

  try {
    if (req.method === 'POST') req.body = await parseBody(req);
    const rawEmail = String((req.body && req.body.email) || '').trim();
    const source = String((req.body && req.body.source) || 'site').slice(0, 40).replace(/[^a-z0-9_-]/gi, '') || 'site';

    const ip = (req.headers && (req.headers['x-forwarded-for'] || req.headers['x-real-ip']) || '').toString().split(',')[0].trim();
    if (ip && throttled(ip)) {
      return res.status(429).json({ ok: false, error: 'Too many signups from this connection — try again in a minute.' });
    }

    if (!rawEmail) return res.status(400).json({ ok: false, error: 'Email address is required.' });
    if (rawEmail.length > 254) return res.status(400).json({ ok: false, error: 'That email address is too long.' });
    const email = rawEmail.toLowerCase();
    if (!EMAIL_RE.test(email)) return res.status(400).json({ ok: false, error: 'Enter a valid email address.' });

    const result = await serialize(async () => {
      for (let attempt = 0; attempt < 3; attempt++) {
        const store = await readRemote();
        if (store.subscribers.some((s) => s.email === email)) {
          return { ok: true, alreadySubscribed: true, count: store.count };
        }
        store.subscribers.push({
          email,
          subscribedAt: new Date().toISOString(),
          source,
          tier: 'free',
          status: 'active',
          unsubToken: crypto.createHash('sha256').update(email + 'the-signal-newsletter').digest('hex').slice(0, 16),
        });
        const saved = await writeRemote(store);
        if (saved.ok) return { ok: true, alreadySubscribed: false, count: store.subscribers.length };
        if (!saved.conflict) return { ok: false, error: saved.error };
        // conflict: another writer moved the file — loop re-reads and re-appends
      }
      return { ok: false, error: 'Storage write conflicted repeatedly' };
    });

    if (!result.ok) {
      return res.status(503).json({ ok: false, error: 'We could not save your subscription right now — please try again in a moment.' });
    }

    return res.status(200).json({
      ok: true,
      alreadySubscribed: !!result.alreadySubscribed,
      message: result.alreadySubscribed
        ? "You're already on the list — nothing else to do."
        : "You're subscribed. The next Signal newsletter lands in your inbox.",
    });
  } catch (err) {
    console.error('Newsletter error:', err && err.message);
    return res.status(500).json({ ok: false, error: 'Something went wrong on our end — please try again.' });
  }
}
